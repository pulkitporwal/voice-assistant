document.addEventListener('DOMContentLoaded', () => {
    const micButton = document.getElementById('record-btn');
    const commandInput = document.getElementById('command-input');
    const cpuBar = document.getElementById('cpu-bar');
    const ramBar = document.getElementById('ram-bar');
    const notifications = document.getElementById('notifications');

    const urlParams = new URLSearchParams(window.location.search);
    let sessionId = urlParams.get("session_id");
    if (!sessionId) {
        sessionId = Math.random().toString(36).substring(2);
        window.history.replaceState({}, '', `?session_id=${sessionId}`);
    }

    let isRecording = false;
    let mediaRecorder;
    let chunks = [];

    // Fake resource utilization updater
    setInterval(() => {
        cpuBar.style.width = `${Math.floor(Math.random() * 100)}%`;
        ramBar.style.width = `${Math.floor(Math.random() * 100)}%`;
    }, 1000);

    // Initialize mic access
    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ audio: true })
            .then((stream) => {
                mediaRecorder = new MediaRecorder(stream);

                mediaRecorder.ondataavailable = (e) => {
                    chunks.push(e.data);
                };

                mediaRecorder.onstop = async () => {
                    const blob = new Blob(chunks, { type: "audio/mp4; codecs=opus" });
                    chunks = [];

                    const formData = new FormData();
                    formData.append("file", blob, `${Date.now()}.mp4`);

                    try {
                        const res = await fetch(`/agent/chat/${sessionId}`, {
                            method: "POST",
                            body: formData
                        });

                        const data = await res.json();
                        if (data.audio_url) {
                            playAudio(data.audio_url);
                        }
                    } catch (error) {
                        console.error("Error during conversation:", error);
                    }
                };
            })
            .catch((err) => {
                console.error(`Microphone access error: ${err}`);
            });
    }

    micButton.addEventListener("click", () => {
        if (!mediaRecorder) return;

        if (!isRecording) {
            mediaRecorder.start();
            isRecording = true;
            micButton.classList.add("recording");
            notifications.innerHTML = "Listening...";
        } else {
            mediaRecorder.stop();
            isRecording = false;
            micButton.classList.remove("recording");
            notifications.innerHTML = "Processing...";
        }
    });

    function playAudio(url) {
        const audio = new Audio(url);
        audio.autoplay = true;

        micButton.classList.add("speaking"); // Start speaking animation

        audio.onended = () => {
            micButton.classList.remove("speaking"); // Stop speaking animation
            notifications.innerHTML = "Ready to listen...";
        };

        audio.play().catch(err => {
            console.error("Audio playback failed:", err);
            micButton.classList.remove("speaking");
        });
    }

    commandInput.addEventListener("keydown", async (e) => {
        if (e.key === "Enter" && commandInput.value.trim() !== "") {
            try {
                const response = await fetch("http://127.0.0.1:5000/generate", {
                    method: "POST",
                    headers: {
                        "api-key": "ap2_138598dc-e5e7-42e2-83ab-c957c93e37d0",
                        "Authorization": `Bearer ap2_138598dc-e5e7-42e2-83ab-c957c93e37d0`,
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        "text": commandInput.value,
                        "voiceId": "en-US-natalie",
                        "format": "mp3"
                    })
                });

                const data = await response.json();
                if (data.audio_url) {
                    playAudio(data.audio_url);
                }
            } catch (error) {
                console.error("Error fetching audio:", error);
            }
        }
    });
});
