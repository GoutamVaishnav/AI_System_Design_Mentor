import os

from langchain_groq import ChatGroq


def get_chat_model(temperature: float = 0.2):
    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        temperature=temperature,
        max_retries=2,
    )

