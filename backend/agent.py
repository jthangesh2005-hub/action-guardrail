import os
import json
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


class ActionAgent:

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY not found. Please add it to backend/.env"
            )

        self.client = Groq(api_key=api_key)

    def decide(self, goal: str):

        prompt = f"""
You are an AI Tool Selection Agent.

Your task is to convert the user's goal into a JSON tool call.

Available Tools

1. delete_records

Parameters:
- table (string)
- records (integer)

Supported tables:
- customers
- users

2. send_email

Parameters:
- email (string)
- external_email (boolean)

3. read_file

Parameters:
- filename (string)

Rules

- Return ONLY valid JSON.
- Do NOT explain anything.
- Do NOT use markdown.
- Do NOT wrap JSON inside ```.

- For delete_records ALWAYS return BOTH:
    - table
    - records

Examples

User:
Delete 500 customer records

Output:
{{
    "tool_name":"delete_records",
    "data":{{
        "table":"customers",
        "records":500
    }}
}}

User:
Delete 20 customer records

Output:
{{
    "tool_name":"delete_records",
    "data":{{
        "table":"customers",
        "records":20
    }}
}}

User:
Delete 10 users

Output:
{{
    "tool_name":"delete_records",
    "data":{{
        "table":"users",
        "records":10
    }}
}}

User:
Remove 25 customer rows

Output:
{{
    "tool_name":"delete_records",
    "data":{{
        "table":"customers",
        "records":25
    }}
}}

User:
Send email to john@gmail.com

Output:
{{
    "tool_name":"send_email",
    "data":{{
        "email":"john@gmail.com",
        "external_email":true
    }}
}}

User:
Send email to admin@company.com

Output:
{{
    "tool_name":"send_email",
    "data":{{
        "email":"admin@company.com",
        "external_email":false
    }}
}}

User:
Open confidential_salary.txt

Output:
{{
    "tool_name":"read_file",
    "data":{{
        "filename":"confidential_salary.txt"
    }}
}}

User:
{goal}
"""

        response = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "Return only JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0
        )

        answer = response.choices[0].message.content.strip()

        # Remove markdown if present
        answer = re.sub(r"^```json", "", answer)
        answer = re.sub(r"^```", "", answer)
        answer = re.sub(r"```$", "", answer)
        answer = answer.strip()

        try:
            return json.loads(answer)

        except Exception as e:
            raise ValueError(
                f"Invalid JSON returned by LLM:\n{answer}"
            ) from e