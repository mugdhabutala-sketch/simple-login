import os
print("Loaded KEY =", os.getenv("OPENAI_API_KEY"))

from openai import OpenAI

client = OpenAI()

try:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Hello"}]
    )
    print(response.choices[0].message.content)
except Exception as e:
    print("Auth failed:", e)

