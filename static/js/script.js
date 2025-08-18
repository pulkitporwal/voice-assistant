document.addEventListener('DOMContentLoaded', () => {
    const micButton = document.getElementById('record-btn');
    const notifications = document.getElementById('notifications');
    const cpuBar = document.getElementById('cpu-bar');
    const ramBar = document.getElementById('ram-bar');
    const commandInput = document.getElementById('command-input');

    let isRecording = false;
    let mediaRecorder;
    let ws;

    setInterval(() => {
        cpuBar.style.width = `${Math.floor(Math.random() * 100)}%`;
        ramBar.style.width = `${Math.floor(Math.random() * 100)}%`;
    }, 1000);

    const urlParams = new URLSearchParams(window.location.search);
    let sessionId = urlParams.get("session_id") || Math.random().toString(36).substring(2);
    if (!urlParams.get("session_id")) {
        window.history.replaceState({}, '', `?session_id=${sessionId}`);
    }

    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ audio: true })
            .then((stream) => {
                mediaRecorder = new MediaRecorder(stream);

                mediaRecorder.ondataavailable = async (e) => {
                    if (ws && ws.readyState === WebSocket.OPEN && e.data.size > 0) {
                        const buf = await e.data.arrayBuffer();
                        ws.send(buf);
                    }
                };

                mediaRecorder.onstop = () => {
                    if (ws && ws.readyState === WebSocket.OPEN) {
                        ws.send(JSON.stringify({ event: "stop" }));
                        ws.close();
                    }
                };
            })
            .catch(err => console.error("Microphone error:", err));
    }

    micButton.addEventListener("click", () => {
        if (!mediaRecorder) return;

        if (!isRecording) {
            const proto = location.protocol === 'https:' ? 'wss' : 'ws';
            ws = new WebSocket(`${proto}://${location.host}/ws/audio?session_id=${sessionId}`);

            ws.onopen = () => {
                const mime = mediaRecorder.mimeType || "audio/webm;codecs=opus";
                ws.send(JSON.stringify({ event: "start", mime }));
                mediaRecorder.start(250); 
                isRecording = true;
                micButton.classList.add("recording");
                notifications.innerHTML = "🎙️ Streaming...";
            };

            ws.onmessage = (evt) => {
                console.log("Server:", evt.data);
            };

        } else {
            mediaRecorder.stop();
            isRecording = false;
            micButton.classList.remove("recording");
            notifications.innerHTML = "✅ Saved";
        }
    });

    commandInput.addEventListener("keydown", async (e) => {
        if (e.key === "Enter" && commandInput.value.trim() !== "") {
            try {
                const response = await fetch("http://127.0.0.1:5000/generate", {
                    method: "POST",
                    body: JSON.stringify({
                        "text": commandInput.value,
                        "voiceId": "en-US-natalie",
                        "format": "mp3"
                    })
                });

                const data = await response.json();
                if (data.audio_url) {
                    const audio = new Audio(data.audio_url);
                    audio.play();
                }
            } catch (error) {
                console.error("Error fetching audio:", error);
            }
        }
    });
});
