from flask import Flask, render_template, request, jsonify
from flask_sock import Sock
import requests
import os
from dotenv import load_dotenv
import assemblyai as aai
from groq import Groq


load_dotenv()

app = Flask(__name__)
sock = Sock(app)
MURF_API_KEY = os.getenv("MURF_API_KEY")
aai.settings.api_key = os.getenv("ASSEMBLY_API_KEY")
MURF_TTS_API_END_POINT = 'https://api.murf.ai/v1/speech/generate'
UPLOAD_FOLDER = 'uploads' 
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

groq_client = Groq(
    api_key=os.getenv("GROQ_API_KEY"),
)

chat_sessions = {}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def index():
    return render_template('index.html')

@app.post('/generate')
def generate():
    input_data = request.get_json()
    if not input_data or "text" not in input_data:
        return jsonify({"error": "Text is required"}), 400

    if not MURF_API_KEY:
        return jsonify({"error": "MURF_API_KEY is not set in environment"}), 500

    headers = {
        "api-key": MURF_API_KEY,
        "Authorization": f"Bearer {MURF_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "text": input_data["text"],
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
            return jsonify({"error": "Audio URL not found in response"}), 500

        return jsonify({"audio_url": audio_url})

    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500


@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return 'No file part in the request.'
    
    file = request.files['file']
    print(file)
    
    if file.filename == '':
        return 'No file selected.'

    file.save(os.path.join(app.config['UPLOAD_FOLDER'], file.filename))
    return f'File "{file.filename}" uploaded successfully!'


@app.route('/transcribe/file', methods=['POST'])
def transcribe_file():
    if 'file' not in request.files:
        return 'No file part in the request.'
    
    file = request.files['file']
    print(file)
    
    if file.filename == '':
        return 'No file selected.'

    audio_file = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(audio_file)

    config = aai.TranscriptionConfig(speech_model=aai.SpeechModel.best)

    transcript = aai.Transcriber(config=config).transcribe(audio_file)

    if transcript.status == "error":
        raise RuntimeError(f"Transcription failed: {transcript.error}")
        
    return jsonify({"transcript": transcript.text})

@app.route('/tts/echo', methods=['POST'])
def tts_echo():
    if 'file' not in request.files:
        return 'No file part in the request.'
    
    file = request.files['file']
    print(file)
    
    if file.filename == '':
        return 'No file selected.'

    audio_file = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(audio_file)

    config = aai.TranscriptionConfig(speech_model=aai.SpeechModel.best)

    transcript = aai.Transcriber(config=config).transcribe(audio_file)

    if transcript.status == "error":
        raise RuntimeError(f"Transcription failed: {transcript.error}")
    
    headers = {
        "api-key": MURF_API_KEY,
        "Authorization": f"Bearer {MURF_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "text": transcript.text,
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
            return jsonify({"error": "Audio URL not found in response"}), 500

        return jsonify({"audio_url": audio_url})

    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500
    
@app.route('/llm/query', methods=['POST'])
def llm_query():
    if 'file' not in request.files:
        return 'No file part in the request.'
    
    file = request.files['file']
    
    if file.filename == '':
        return 'No file selected.'

    audio_file = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(audio_file)

    config = aai.TranscriptionConfig(speech_model=aai.SpeechModel.best)

    transcript = aai.Transcriber(config=config).transcribe(audio_file)

    if transcript.status == "error":
        raise RuntimeError(f"Transcription failed: {transcript.error}")
    
   
    chat_completion = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant. Next Message is your command from your owner and remember since you are voice assistant so don't give long long phrases just be short and concise."
                },
                {
                    "role": "user",
                    "content": transcript.text,
                }
            ],
            model="llama-3.3-70b-versatile",
        )
    if not chat_completion:
        return jsonify({"error": "No response from LLM"}), 500

    headers = {
        "api-key": MURF_API_KEY,
        "Authorization": f"Bearer {MURF_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "text": chat_completion.choices[0].message.content,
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
            return jsonify({"error": "Audio URL not found in response"}), 500

        return jsonify({"audio_url": audio_url})

    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500


@app.route('/agent/chat/<session_id>', methods=['POST'])
def agent_chat(session_id):
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    audio_file = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(audio_file)

    config = aai.TranscriptionConfig(speech_model=aai.SpeechModel.best)
    transcript = aai.Transcriber(config=config).transcribe(audio_file)

    if transcript.status == "error":
        return jsonify({"error": f"Transcription failed: {transcript.error}"}), 500

    user_message = transcript.text.strip()

    if session_id not in chat_sessions:
        chat_sessions[session_id] = []

    chat_sessions[session_id].append({"role": "user", "content": user_message})

    chat_completion = groq_client.chat.completions.create(
        messages=[
            {"role": "system", "content": "You are a helpful assistant. Next Message is your command from your owner and remember since you are voice assistant so don't give long long phrases just be short and concise."}
        ] + chat_sessions[session_id],
        model="llama-3.3-70b-versatile",
    )

    if not chat_completion:
        return jsonify({"error": "No response from LLM"}), 500

    llm_response = chat_completion.choices[0].message.content
    chat_sessions[session_id].append({"role": "assistant", "content": llm_response})

    headers = {
        "api-key": MURF_API_KEY,
        "Authorization": f"Bearer {MURF_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "text": llm_response,
        "voiceId": "en-US-natalie",
        "format": "mp3"
    }

    try:
        response = requests.post(MURF_TTS_API_END_POINT, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        audio_url = data.get("audioFile")

        if not audio_url:
            return jsonify({"error": "Audio URL not found"}), 500

        return jsonify({
            "audio_url": audio_url,
            "transcript": user_message,
            "llm_response": llm_response,
            "chat_history": chat_sessions[session_id]
        })

    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500
    
@sock.route('/ws')
def websocket(ws):
    while True:
        data = ws.receive()
        if data is None:  
            break
        ws.send(f"Echo: {data}") 

if __name__ == "__main__":
    app.run(debug=True)
