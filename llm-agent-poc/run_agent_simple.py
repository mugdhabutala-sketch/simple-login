# run_agent_simple.py
"""
Simple POC agent loop that avoids LangChain's agent helpers.
It asks the chat model to return a single JSON action like:
{"action": "fetch_url", "args": ["http://127.0.0.1:5000/login"]}
or
{"action": "browse_and_check", "args": ["http://127.0.0.1:5000/login", "h1"]}

Then this script calls the corresponding Python function from tools.py,
captures the output, and asks the model to produce a short human report.
"""
import json
import os
import sys
from time import sleep

# Import chat model in a version-friendly way
try:
    from langchain_openai import ChatOpenAI
except Exception:
    try:
        from langchain.chat_models import ChatOpenAI
    except Exception as e:
        print("ERROR: cannot import ChatOpenAI. Install langchain-openai or ensure langchain v1+ supports ChatOpenAI.")
        raise

# Import your tools
from tools import fetch_url, browse_and_check

# Helper: call the LLM with a prompt and return text
def call_llm(prompt: str, max_tokens: int = 512) -> str:
    llm = ChatOpenAI(temperature=0)  # deterministic for POC
    resp = llm(prompt=prompt, max_tokens=max_tokens)
    # resp may be a LangChain model return type; attempt to extract string
    if isinstance(resp, str):
        return resp
    try:
        # Some versions return an object with .content or .generations
        if hasattr(resp, "content"):
            return resp.content
        if hasattr(resp, "generations"):
            gens = resp.generations
            if isinstance(gens, list) and len(gens) and hasattr(gens[0], "text"):
                return gens[0].text
            if isinstance(gens, list) and len(gens) and isinstance(gens[0], dict) and "text" in gens[0]:
                return gens[0]["text"]
    except Exception:
        pass
    # Fallback
    return str(resp)

# Instruction that describes available tools and desired JSON format
TOOL_PROMPT = """
You are an assistant that outputs **exact JSON** describing a single tool call to perform.
Available tools:
1) fetch_url(url) -> returns string like "status=200; snippet=..."
2) browse_and_check(url, selector='h1') -> returns string like "selector_found=True; text=..."

Respond with a JSON object (no surrounding explanation) in this exact shape:
{"action": "<tool_name>", "args": [arg1, arg2, ...]}

Example:
{"action": "fetch_url", "args": ["http://127.0.0.1:5000/login"]}

Only output valid JSON. After the script runs the tool, it will send you the tool output and ask you to make a short human-readable report.
"""

def get_action_from_model(goal: str, retries: int = 2) -> dict:
    strict_prompt = TOOL_PROMPT + (
        "\nGoal: " + goal +
        "\n\nIMPORTANT: Output ONLY valid JSON and nothing else. Do NOT include backticks or explanation." +
        "\nExample output (exact format):\n"
        '{"action": "fetch_url", "args": ["http://127.0.0.1:5000/login"]}\n'
        "Return JSON now."
    )
    for attempt in range(1, retries + 2):
        raw = call_llm(strict_prompt)
        print(f"\n--- RAW MODEL RESPONSE (attempt {attempt}) ---\n{raw}\n--- END RAW ---\n")
        # Attempt to extract JSON object between first { and last }
        try:
            start = raw.find("{")
            end = raw.rfind("}") + 1
            json_text = raw[start:end]
            action = json.loads(json_text)
            # basic validation
            if "action" in action and "args" in action:
                return action
            else:
                print("Parsed JSON missing required keys:", action)
        except Exception as e:
            print("JSON parse failed:", e)
        # if we reach here, try again with a shorter prompt (ask to respond only with one-line JSON)
        strict_prompt = "Only return a single-line JSON object with keys 'action' and 'args'. Example: {\"action\":\"fetch_url\",\"args\":[\"http://127.0.0.1:5000/login\"]}\nGoal: " + goal
    # final fallback: raise with last raw response printed above
    raise ValueError("Failed to parse JSON from model after retries. See raw responses above.")

def ask_model_for_report(goal: str, action: dict, tool_output: str) -> str:
    prompt = (
        f"You were asked to: {goal}\n\n"
        f"The agent decided to call: {json.dumps(action)}\n\n"
        f"The tool returned:\n{tool_output}\n\n"
        "Write a short (2-4 sentence) bug report / summary for a human."
    )
    return call_llm(prompt, max_tokens=256)

def main():
    if not os.getenv("OPENAI_API_KEY"):
        print("WARNING: OPENAI_API_KEY not set in environment. Set it before running.")
    # Pick your goal
    goal = "Check http://127.0.0.1:5000/login and check whether an H1 heading exists on the page. Produce a tool call that performs the check."
    print("Goal:", goal)

    # 1) Ask model for a single action
    try:
        action = get_action_from_model(goal)
    except Exception:
        print("Aborting due to parse error.")
        sys.exit(1)

    print("Model action:", action)

    # 2) Execute the corresponding tool
    tool_name = action.get("action")
    args = action.get("args", [])

    tool_output = "ERROR: unknown tool"
    try:
        if tool_name == "fetch_url":
            if len(args) < 1:
                raise ValueError("fetch_url requires 1 arg")
            tool_output = fetch_url(args[0])
        elif tool_name == "browse_and_check":
            if len(args) == 1:
                tool_output = browse_and_check(args[0])
            else:
                tool_output = browse_and_check(args[0], args[1])
        else:
            tool_output = f"Unknown tool: {tool_name}"
    except Exception as e:
        tool_output = f"Tool execution error: {e}"

    print("Tool output:", tool_output)

    # 3) Ask the model to summarize/report
    report = ask_model_for_report(goal, action, tool_output)
    print("\n=== AGENT REPORT ===\n", report)

if __name__ == "__main__":
    main()
