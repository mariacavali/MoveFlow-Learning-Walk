from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_session(study_text):
    prompt = f"""
Turn the following study material into:

1. Learning Section 1
2. Movement Activity
3. Learning Section 2
4. Movement Activity
5. Learning Section 3
6. Short Recap

Study Material:
{study_text}
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content