from message_guide import message_guide
from Ai_Client import call_ai


def call_MessageWriter_ai(description: str, reasons: list[str], language: str = "German") -> str:
    prompt = (
        f"Listing description:\n{description}\n\n"
        f"Use these reasons to highlight suitability: {reasons}\n"
        f"Write a short polite message to the lister in {language}, under 150 words."
    )
    messages = [message_guide, prompt]
    return call_ai(messages, max_tokens=400, temperature=0.4)
