from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_session(study_text):
    if not study_text.strip():
        return "Please paste or upload some study material first."

    prompt = f"""
Turn the study material below into a clear active learning session.

Return ONLY Markdown using exactly these headings:

## 📖 Learning Section 1
Explain the first important idea simply.

## 💭 Reflection Question 1
Ask one short reflection question.

## 🚶 Movement Activity 1
Give one short movement activity connected to the topic.

## 📖 Learning Section 2
Explain the second important idea simply.

## 💭 Reflection Question 2
Ask one short reflection question.

## 🚶 Movement Activity 2
Give another short movement activity connected to the topic.

## 📖 Learning Section 3
Explain the third important idea simply.

## 💭 Reflection Question 3
Ask one short reflection question.

## ✅ Recap
Give 3 to 5 short bullet points.

Keep the full response concise, practical, and easy to follow.

Study material:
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