import os
import assemblyai as aai
from dotenv import load_dotenv

load_dotenv()

aai.settings.api_key = os.getenv("ASSEMBLY_API_KEY")


def transcribe_audio_file(file, upload_folder):
    if not file or file.filename == '':
        return {"error": "No file provided."}

    audio_file = os.path.join(upload_folder, file.filename)
    file.save(audio_file)

    config = aai.TranscriptionConfig(speech_model=aai.SpeechModel.best)

    transcript = aai.Transcriber(config=config).transcribe(audio_file)

    if transcript.status == "error":
        raise RuntimeError(f"Transcription failed: {transcript.error}")

    return {"transcript": transcript.text}
