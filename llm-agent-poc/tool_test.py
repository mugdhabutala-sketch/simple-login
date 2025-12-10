#heading test case if present or not

from openai import OpenAI
from playwright.sync_api import sync_playwright
import json

client = OpenAI()

# -------------------------------
# 1. TOOL: Check if H1 exists
# -------------------------------
def check_h1_heading(url: str):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url, timeout=30000)

        # check for h1
        h1_elements = page.query_selector_all("h1")

        exists = len(h1_elements) > 0
        heading_text = h1_elements[0].inner_text() if exists else None

        browser.close()

        return {
            "h1_exists": exists,
            "heading_text": heading_text
        }


# -------------------------------
# 2. LLM + TOOL DEFINITION
# -------------------------------
tools = [
    {
        "type": "function",
        "function": {
            "name": "check_h1_heading",
            "description": "Check whether an H1 heading exists on a given webpage",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string"}
                },
                "required": ["url"]
            }
        }
    }
]

# -------------------------------
# 3. USER QUERY → LLM DECIDES IF TOOL NEEDED
# -------------------------------
user_message = "Check http://127.0.0.1:5000/login and tell me if it has an H1 heading."

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": user_message}],
    tools=tools,
    tool_choice="auto"  # let model decide
)

message = response.choices[0].message

# -------------------------------
# 4. If model called a tool → execute it
# -------------------------------
if message.tool_calls:
    for tool_call in message.tool_calls:
        if tool_call.function.name == "check_h1_heading":
            args = json.loads(tool_call.function.arguments)
            tool_result = check_h1_heading(**args)

            # send tool result back to LLM
            final_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "user", "content": user_message},
                    message,  # assistant tool call
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(tool_result),
                    }
                ],
            )

            print("\n=== FINAL ANSWER ===")
            print(final_response.choices[0].message.content)

else:
    print("Model did not call a tool!")
