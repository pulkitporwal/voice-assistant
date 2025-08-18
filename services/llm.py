import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

groq_client = Groq(
    api_key=os.getenv("GROQ_API_KEY"),
)

def queryLLM(query: str) -> str:
    response = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant. Next Message is your command from your owner and remember since you are voice assistant so don't give long long phrases just be short and concise."
                },
                {
                    "role": "user",
                    "content": query,
                }
            ],
            model="llama-3.3-70b-versatile",
        )
    if not response:
        raise Exception("No Response from LLM")
    
    return response