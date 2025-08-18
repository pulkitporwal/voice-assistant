from flask import Flask, render_template, request, jsonify
from flask_sock import Sock
import os
from dotenv import load_dotenv

from services.stt import transcribe_audio_file
from services.tts import generateAudio
from services.llm import queryLLM

load_dotenv()

app = Flask(__name__)
sock = Sock(app)
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

chat_sessions = {}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/generate")
def generate():
    input_data = request.get_json()
    if not input_data or "text" not in input_data:
        return jsonify({"error": "Text is required"}), 400

    try:
        audio = generateAudio(input_data["text"])
        return jsonify(audio)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return "No file part in the request."
    
    file = request.files["file"]
    if file.filename == "":
        return "No file selected."

    file.save(os.path.join(app.config["UPLOAD_FOLDER"], file.filename))
    return f'File "{file.filename}" uploaded successfully!'


@app.route("/transcribe/file", methods=["POST"])
def transcribe_file():
    if "file" not in request.files:
        return "No file part in the request."
    
    file = request.files["file"]
    if file.filename == "":
        return "No file selected."

    try:
        transcript = transcribe_audio_file(file, app.config["UPLOAD_FOLDER"])
        return jsonify(transcript)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/tts/echo", methods=["POST"])
def tts_echo():
    if "file" not in request.files:
        return "No file part in the request."
    
    file = request.files["file"]
    if file.filename == "":
        return "No file selected."

    try:
        transcript = transcribe_audio_file(file, app.config["UPLOAD_FOLDER"])

        audio = generateAudio(transcript["transcript"])
        return jsonify(audio)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/llm/query", methods=["POST"])
def llm_query():
    if "file" not in request.files:
        return "No file part in the request."
    
    file = request.files["file"]
    if file.filename == "":
        return "No file selected."

    try:
        transcript = transcribe_audio_file(file, app.config["UPLOAD_FOLDER"])
        user_text = transcript["transcript"]

        chat_response = queryLLM(user_text)
        llm_text = chat_response.choices[0].message.content

        audio = generateAudio(llm_text)

        return jsonify({"audio_url": audio["audio_url"], "llm_response": llm_text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/agent/chat/<session_id>", methods=["POST"])
def agent_chat(session_id):
    if "file" not in request.files:
        return jsonify({"error": "No file part in the request"}), 400
    
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    try:
        transcript = transcribe_audio_file(file, app.config["UPLOAD_FOLDER"])
        user_message = transcript["transcript"]

        if session_id not in chat_sessions:
            chat_sessions[session_id] = []
        chat_sessions[session_id].append({"role": "user", "content": user_message})

        chat_response = queryLLM(user_message)
        llm_response = chat_response.choices[0].message.content
        chat_sessions[session_id].append({"role": "assistant", "content": llm_response})

        audio = generateAudio(llm_response)

        return jsonify({
            "audio_url": audio["audio_url"],
            "transcript": user_message,
            "llm_response": llm_response,
            "chat_history": chat_sessions[session_id]
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@sock.route("/ws")
def websocket(ws):
    while True:
        data = ws.receive()
        if data is None:
            break
        ws.send(f"Echo: {data}")


if __name__ == "__main__":
    app.run(debug=True)
