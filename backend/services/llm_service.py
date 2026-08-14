from typing import Dict, Any
import ollama
from google import genai

LLM_PROVIDER = "ollama"


def generate_response(prompt: str) -> str:

    if LLM_PROVIDER == "ollama":
        response = ollama.chat(
            model="qwen3:4b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            think=False
        )

        content = response["message"]["content"]

        if "</think>" in content:
            content = content.split("</think>", 1)[1].strip()

        return content

    if LLM_PROVIDER == "gemini":
        gemini_client = genai.Client()

        response = gemini_client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt
        )

        return response.text

    raise ValueError(f"Unsupported LLM provider: {LLM_PROVIDER}")


def summarize_statistics(stats: Dict[str, Any]) -> str:

    prompt = f"""
You are SportSphere AI, a cricket analytics assistant.

Summarize the following statistics clearly and accurately.

Statistics: {stats}

Do not invent any statistics that are not provided.
"""

    return generate_response(prompt)


def generate_analytics_response(
    question: str,
    analytics: Dict[str, Any]
) -> str:

    prompt = f"""
You are SportSphere AI, a cricket analytics assistant.

Answer the user's question directly and naturally.
Use only the information contained in the analytics.
Do not invent or assume statistics or facts.
Do not mention that the answer is based on "provided analytics" or "provided data".
Keep the response concise unless the user asks for more detail.
Describe statistics without making unsupported qualitative judgments.

User question: {question}

Analytics: {analytics}
"""

    return generate_response(prompt)

if __name__ == "__main__":

    stats = {
        "player": "V Kohli",
        "runs": 9346,
        "balls": 6930,
        "fours": 847,
        "sixes": 317,
        "strike_rate": 134.86
    }

    print(generate_analytics_response(
        "Show me Virat Kohli stats",
        stats
    ))