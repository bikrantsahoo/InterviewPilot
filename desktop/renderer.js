const startBtn = document.getElementById("start");
const stopBtn = document.getElementById("stop");
const statusEl = document.getElementById("status");
const transcriptEl = document.getElementById("transcript");
const answerEl = document.getElementById("answer");
const messageEl = document.getElementById("message");
const providerEl = document.getElementById("provider");
const styleEl = document.getElementById("style");

let stream = null;
let recorder = null;
let active = false;
let processing = false;

function setStatus(text, live = false) {
  statusEl.textContent = text;
  statusEl.classList.toggle("live", live);
}

async function sendChunk(blob) {
  if (!blob || blob.size < 1500 || processing) return;
  processing = true;
  try {
    const form = new FormData();
    form.append("audio", blob, "mic-chunk.webm");
    form.append("provider", providerEl.value);
    form.append("answer_style", styleEl.value);

    const response = await fetch(`${window.copilot.backendUrl}/answer`, {
      method: "POST",
      body: form
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Backend request failed");
    if (data.transcript) {
      transcriptEl.textContent = data.transcript;
      transcriptEl.classList.remove("muted");
    }
    if (data.answer) {
      answerEl.textContent = data.answer;
      answerEl.classList.remove("muted");
    }
  } catch (err) {
    messageEl.textContent = `Error: ${err.message}`;
  } finally {
    processing = false;
  }
}

async function start() {
  try {
    messageEl.textContent = "Requesting microphone permission…";
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const mimeType = MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
      ? "audio/webm;codecs=opus" : "";
    recorder = new MediaRecorder(stream, mimeType ? { mimeType } : undefined);
    recorder.ondataavailable = event => sendChunk(event.data);
    recorder.start(5000);
    active = true;
    startBtn.disabled = true;
    stopBtn.disabled = false;
    setStatus("Listening", true);
    messageEl.textContent = "Microphone active. Speak clearly; chunks are sent for transcription.";
  } catch (err) {
    messageEl.textContent = `Microphone error: ${err.message}`;
    setStatus("Stopped");
  }
}

function stop() {
  active = false;
  if (recorder && recorder.state !== "inactive") recorder.stop();
  if (stream) stream.getTracks().forEach(track => track.stop());
  stream = null;
  recorder = null;
  startBtn.disabled = false;
  stopBtn.disabled = true;
  setStatus("Stopped");
  messageEl.textContent = "Listening stopped.";
}

startBtn.addEventListener("click", start);
stopBtn.addEventListener("click", stop);
window.addEventListener("beforeunload", stop);
