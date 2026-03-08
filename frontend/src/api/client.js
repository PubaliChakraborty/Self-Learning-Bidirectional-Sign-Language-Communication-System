import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000",
  timeout: 10000,
});

export async function recognizeFrame(imageBase64) {
  try {
    const response = await api.post("/api/recognize/frame", { image: imageBase64 });
    return response.data;
  } catch (error) {
    console.error("recognizeFrame error", error);
    throw error;
  }
}

export async function textToSign(text) {
  try {
    const response = await api.post("/api/text-to-sign", { text });
    return response.data;
  } catch (error) {
    console.error("textToSign error", error);
    throw error;
  }
}

export async function submitFeedback(imageBase64, correctLabel) {
  try {
    const response = await api.post("/api/feedback", {
      image_base64: imageBase64,
      correct_label: correctLabel,
    });
    return response.data;
  } catch (error) {
    console.error("submitFeedback error", error);
    throw error;
  }
}

export async function textToSpeech(text) {
  try {
    const response = await api.post(
      "/api/tts",
      { text, language: "en" },
      { responseType: "blob" }
    );
    const blob = new Blob([response.data], { type: "audio/mpeg" });
    const audioUrl = URL.createObjectURL(blob);
    const audio = new Audio(audioUrl);
    audio.play();
    return audio;
  } catch (error) {
    console.error("textToSpeech error", error);
    throw error;
  }
}

export async function speechToText(audioBlob) {
  try {
    const formData = new FormData();
    const file = new File([audioBlob], "audio.webm", { type: "audio/webm" });
    formData.append("audio", file);
    const response = await api.post("/api/stt", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return response.data.transcript;
  } catch (error) {
    console.error("speechToText error", error);
    throw error;
  }
}

export async function getVocabulary() {
  try {
    const response = await api.get("/api/vocabulary");
    return response.data;
  } catch (error) {
    console.error("getVocabulary error", error);
    throw error;
  }
}

export async function checkHealth() {
  try {
    const response = await api.get("/health");
    return response.data;
  } catch (error) {
    console.error("checkHealth error", error);
    throw error;
  }
}




