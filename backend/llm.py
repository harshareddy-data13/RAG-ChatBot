
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


def get_llm():

    models = [
        "openai/gpt-oss-20b",
        "gemma2-9b-it",
    ]

    for model_name in models:
        try:
            llm = ChatGroq(
                groq_api_key=GROQ_API_KEY,
                model=model_name,
                temperature=0,
            )

            return llm

        except Exception:
            continue

    raise RuntimeError("No available Groq models found")
