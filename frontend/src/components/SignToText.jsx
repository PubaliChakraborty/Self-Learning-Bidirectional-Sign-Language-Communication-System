import React, { useEffect, useRef, useState } from 'react';
import { useAppStore } from '../store/appStore';
import WebcamFeed from './WebcamFeed';
import ConfidenceBar from './ConfidenceBar';
import FeedbackModal from './FeedbackModal';
import { textToSpeech } from '../api/client';

export default function SignToText() {
  const {
    transcript,
    currentPrediction,
    showFeedback,
    feedbackImage,
    appendToTranscript,
    addSpace,
    backspace,
    clearTranscript,
    setCurrentPrediction,
    triggerFeedback,
    dismissFeedback,
  } = useAppStore();

  const [predictionBuffer, setPredictionBuffer] = useState(null);
  const [bufferTimer, setBufferTimer] = useState(null);
  const [currentFrame, setCurrentFrame] = useState(null);
  const webcamRef = useRef(null);

  useEffect(() => {
    if (!currentPrediction || !currentPrediction.label) return;

    if (currentPrediction.confidence >= 0.65) {
      if (
        predictionBuffer &&
        predictionBuffer.label === currentPrediction.label &&
        predictionBuffer.confidence >= 0.65
      ) {
        if (bufferTimer) {
          clearTimeout(bufferTimer);
        }

        const timer = setTimeout(() => {
          if (currentPrediction.confidence >= 0.80) {
            appendToTranscript(currentPrediction.label);
          } else if (currentPrediction.confidence >= 0.65) {
            setPredictionBuffer({ ...currentPrediction, needsConfirmation: true });
          }
          setBufferTimer(null);
        }, 1500);

        setBufferTimer(timer);
      } else {
        setPredictionBuffer(currentPrediction);
      }
    } else if (currentPrediction.confidence < 0.65 && currentFrame) {
      triggerFeedback(currentFrame);
    }

    return () => {
      if (bufferTimer) {
        clearTimeout(bufferTimer);
      }
    };
  }, [currentPrediction, predictionBuffer, currentFrame, appendToTranscript, triggerFeedback]);

  const handlePrediction = (result) => {
    setCurrentPrediction(result);
  };

  const handleFrameCapture = (frame) => {
    setCurrentFrame(frame);
  };

  const handleSpeak = async () => {
    if (!transcript.trim()) return;
    try {
      await textToSpeech(transcript);
    } catch (err) {
      console.error('TTS error:', err);
      alert('Failed to speak text');
    }
  };

  const handleYes = () => {
    if (predictionBuffer && predictionBuffer.label) {
      appendToTranscript(predictionBuffer.label);
      setPredictionBuffer(null);
    }
  };

  const handleNo = () => {
    if (currentFrame) {
      triggerFeedback(currentFrame);
    }
    setPredictionBuffer(null);
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.80) return 'bg-green-500';
    if (confidence >= 0.65) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  const getMethodBadge = (method) => {
    return method === 'sgd_landmarks' ? 'Landmarks' : 'CNN';
  };

  return (
    <div className="flex gap-6 p-6 h-[calc(100vh-200px)]">
      <div className="w-1/2">
        <div className="bg-gray-800 rounded-lg p-4 h-full">
          <WebcamFeed onPrediction={handlePrediction} />
        </div>
      </div>

      <div className="w-1/2 flex flex-col gap-4">
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Current Prediction</h3>
          {currentPrediction ? (
            <>
              <div className="text-8xl font-bold text-center text-white mb-4">
                {currentPrediction.label.toUpperCase()}
              </div>
              <ConfidenceBar confidence={currentPrediction.confidence} />
              <div className="flex gap-2 mt-4 justify-center">
                <span
                  className={`px-3 py-1 rounded-full text-sm font-medium ${getConfidenceColor(
                    currentPrediction.confidence
                  )} text-white`}
                >
                  {getMethodBadge(currentPrediction.method)}
                </span>
                <span
                  className={`px-3 py-1 rounded-full text-sm font-medium ${getConfidenceColor(
                    currentPrediction.confidence
                  )} text-white`}
                >
                  {Math.round(currentPrediction.confidence * 100)}%
                </span>
              </div>

              {currentPrediction.confidence >= 0.65 &&
                currentPrediction.confidence < 0.80 &&
                predictionBuffer?.needsConfirmation && (
                  <div className="mt-4 p-4 bg-yellow-900 bg-opacity-50 rounded-lg">
                    <p className="text-white mb-2">
                      Is this <strong>{currentPrediction.label}</strong>?
                    </p>
                    <div className="flex gap-2">
                      <button
                        onClick={handleYes}
                        className="flex-1 bg-green-500 text-white px-4 py-2 rounded font-semibold hover:bg-green-600"
                      >
                        ✅ Yes
                      </button>
                      <button
                        onClick={handleNo}
                        className="flex-1 bg-red-500 text-white px-4 py-2 rounded font-semibold hover:bg-red-600"
                      >
                        ❌ No
                      </button>
                    </div>
                  </div>
                )}
            </>
          ) : (
            <p className="text-gray-400 text-center">Show your hand to the camera</p>
          )}
        </div>

        <div className="bg-gray-800 rounded-lg p-6 flex-1 flex flex-col">
          <h3 className="text-lg font-semibold text-white mb-4">Transcript</h3>
          <div className="flex-1 bg-navy-dark rounded p-4 overflow-y-auto font-mono text-white text-lg">
            {transcript || <span className="text-gray-500">Your text will appear here...</span>}
          </div>
        </div>

        <div className="bg-gray-800 rounded-lg p-4">
          <div className="flex gap-2">
            <button
              onClick={addSpace}
              className="flex-1 bg-gray-700 text-white px-4 py-2 rounded font-semibold hover:bg-gray-600"
            >
              Space
            </button>
            <button
              onClick={backspace}
              className="flex-1 bg-gray-700 text-white px-4 py-2 rounded font-semibold hover:bg-gray-600"
            >
              ⌫ Backspace
            </button>
            <button
              onClick={clearTranscript}
              className="flex-1 bg-gray-700 text-white px-4 py-2 rounded font-semibold hover:bg-gray-600"
            >
              🗑️ Clear
            </button>
            <button
              onClick={handleSpeak}
              className="flex-1 bg-gold text-navy-dark px-4 py-2 rounded font-semibold hover:bg-gold-light"
            >
              🔊 Speak
            </button>
          </div>
        </div>
      </div>

      {showFeedback && feedbackImage && (
        <FeedbackModal
          imageBase64={feedbackImage}
          onSubmit={(result) => {
            dismissFeedback();
            if (result.is_new_class) {
              window.location.reload();
            }
          }}
          onDismiss={dismissFeedback}
        />
      )}
    </div>
  );
}


