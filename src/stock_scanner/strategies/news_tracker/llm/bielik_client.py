# import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("SHERLOCK_API_KEY"),
    base_url="https://api-sherlock.cloudferro.com/openai/v1",
    timeout=60.0,
    max_retries=2,
)

MODEL = "speakleash/Bielik-11B-v3.0-Instruct"

# Wklej tutaj swoją stałą instrukcję klasyfikacji
SYSTEM_PROMPT = """
TU_WKLEJ_SWOJ_PROMPT_KLASYFIKACYJNY
"""


def classify_message(message_text: str) -> str | None:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": message_text}],
        temperature=0,
        max_tokens=200,
    )

    result_text = response.choices[0].message.content

    # Parsowanie JSON
    # result = json.loads(result_text)

    return result_text
