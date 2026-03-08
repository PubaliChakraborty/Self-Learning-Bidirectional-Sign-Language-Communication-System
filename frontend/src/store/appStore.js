import { create } from "zustand";

export const useAppStore = create((set, get) => ({
  mode: "sign-to-text",
  transcript: "",
  currentPrediction: null,
  isCapturing: false,
  showFeedback: false,
  feedbackImage: null,
  vocabularyCount: 0,
  feedbackCount: 0,
  modelsLoaded: false,
  lastPrediction: null,
  predictionHoldTime: 0,

  setMode: (mode) => set({ mode }),

  appendToTranscript: (text) =>
    set((state) => ({ transcript: state.transcript + text })),

  addSpace: () =>
    set((state) => ({ transcript: state.transcript + " " })),

  backspace: () =>
    set((state) => ({ transcript: state.transcript.slice(0, -1) })),

  clearTranscript: () => set({ transcript: "" }),

  setCurrentPrediction: (result) => set({ currentPrediction: result }),

  triggerFeedback: (imageBase64) =>
    set({ showFeedback: true, feedbackImage: imageBase64 }),

  dismissFeedback: () => set({ showFeedback: false, feedbackImage: null }),

  setModelsLoaded: (loaded) => set({ modelsLoaded: loaded }),

  setVocabularyCount: (count) => set({ vocabularyCount: count }),

  setFeedbackCount: (count) => set({ feedbackCount: count }),

  setLastPrediction: (prediction) => set({ lastPrediction: prediction }),

  setPredictionHoldTime: (ms) => set({ predictionHoldTime: ms }),
}));




