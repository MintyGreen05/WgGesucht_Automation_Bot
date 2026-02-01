from dotenv import load_dotenv
import os
from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage
from azure.core.credentials import AzureKeyCredential
import time
import logging

load_dotenv()  # loads .env automatically

endpoint = "https://models.github.ai/inference"
model = "microsoft/Phi-4"
token = os.environ["KEY_TOKEN"]

client = ChatCompletionsClient(
    endpoint=endpoint,
    credential=AzureKeyCredential(token),
)

def call_ai(messages: list, max_tokens=400, temperature=0.2, attempts=2, backoff=1.0) -> str:
    #put in a list of messages, first is system, second is user
    final_messages = [
        SystemMessage(messages[0]),
        UserMessage(messages[1]),
    ]
    last_exc = None
    for attempt in range(attempts):
        try:    
            resp = client.complete(
                messages=final_messages,
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=1.0,
            )
            return resp.choices[0].message.content
        except Exception as e:
            print(f"AI call failed (attempt {attempt + 1}): {e}")
            last_exc = e
            logging.warning("AI call failed (%d/%d): %s", attempt+1, attempts, e)
            time.sleep(backoff * (2 ** attempt))
    raise RuntimeError("AI calls failed") from last_exc




