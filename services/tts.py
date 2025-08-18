import os
import requests
from dotenv import load_dotenv

load_dotenv()

MURF_API_KEY = os.getenv("MURF_API_KEY")
MURF_TTS_API_END_POINT = 'https://api.murf.ai/v1/speech/generate'

def generateAudio(transcript: str) -> str:
    if not MURF_API_KEY:
        raise Exception("MURF_API_KEY is missing")

    headers = {
        "api-key": MURF_API_KEY,
        "Authorization": f"Bearer {MURF_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "text": transcript,
        "voiceId": "en-US-natalie",
        "format": "mp3"
    }

    try:
        response = requests.post(MURF_TTS_API_END_POINT, headers=headers, json=payload)
        print("Murf Response:", response.text)
        response.raise_for_status()
        data = response.json()

        audio_url = data.get("audioFile")
        if not audio_url:
            raise Exception("No Audio File URL Received from MURF")
        
        return {"audio_url": audio_url}
    except requests.exceptions.RequestException as e:
        return{"error": str(e)}