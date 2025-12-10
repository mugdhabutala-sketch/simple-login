# agent_e2e.py
import json
import sys
from openai import OpenAI

from tools_e2e import run_e2e_login_sync

client = OpenAI()

def call_llm(prompt: str):
    """Wrapper for OpenAI API — gpt-4o-mini."""
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return resp.choices[0].message.content


TOOL_PROMPT = """
You are an assistant that outputs ONLY JSON describing a single tool call.

Available tool:

run_e2e_login(url, username, password, user_selector?, pass_selector?, submit_selector?, expected_redirect?)

FORMAT:
{
  "action": "run_e2e_login",
  "args": [
    "url",
    "username",
    "password",
    "optional_user_selector",
    "optional_pass_selector",
    "optional_submit_selector",
    "optional_expected_redirect"
  ]
}

Rules:
- Output only JSON
- No comments
- No explanation
- No backticks
"""

def get_action_from_model(goal: str):
    prompt = TOOL_PROMPT + "\nGoal: " + goal + "\nReturn ONLY JSON."
    raw = call_llm(prompt)

    print("\n--- RAW MODEL RESPONSE ---\n", raw, "\n-------------------------\n")

    # Extract JSON
    try:
        start = raw.find("{")
        end = raw.rfind("}") + 1
        cleaned = raw[start:end]
        return json.loads(cleaned)
    except Exception:
        print("❌ JSON parsing failed. Raw output:\n", raw)
        sys.exit(1)


def ask_model_for_report(goal, action, result):
    prompt = f"""
Here is the E2E login test result.

Goal:
{goal}

Tool executed:
{json.dumps(action)}

Tool output:
{json.dumps(result)}

Write a concise 4-sentence QA-style report.
"""
    return call_llm(prompt)


def main():

    goal = """
Run an E2E login test on my Flask app:
URL = http://127.0.0.1:5000/login
username = Mugdha
password = zcpl@123
Verify redirect to /dashboard
"""

    print("🎯 Goal:", goal)

    # Step 1 — ask model for tool call JSON
    action = get_action_from_model(goal)
    print("🤖 Model selected action:", action)

    # Step 2 — extract arguments
    args = action["args"]

    url = args[0]
    username = args[1]
    password = args[2]

    # DEFAULT SELECTORS — prevent empty selector error
    user_sel = args[3] if len(args) > 3 and args[3] else "input[name='username']"
    pass_sel = args[4] if len(args) > 4 and args[4] else "input[name='password']"
    submit_sel = args[5] if len(args) > 5 and args[5] else "button[type='submit']"
    expected_redirect = args[6] if len(args) > 6 and args[6] else "/dashboard"

    print("🧪 Running Playwright automation...")

    # Step 3 — run the actual login test
    result = run_e2e_login_sync(
        url, username, password,
        user_sel, pass_sel, submit_sel,
        expected_redirect
    )

    print("\n🧾 Tool Result:\n", result)

    # Step 4 — final QA summary
    report = ask_model_for_report(goal, action, result)
    print("\n=== FINAL REPORT ===\n", report)


if __name__ == "__main__":
    main()
