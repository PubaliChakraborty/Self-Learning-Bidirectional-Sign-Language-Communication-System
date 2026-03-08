import React, { useState } from 'react';
import { useSpeech } from '../hooks/useSpeech';
import { textToSign, speechToText } from '../api/client';
import SignVideoPlayer from './SignVideoPlayer';

export default function TextToSign() {
  const [inputText, setInputText] = useState('');
  const [signTokens, setSignTokens] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [playbackSpeed, setPlaybackSpeed] = useState(1.0);
  const { startRecording, stopRecording, isRecording, audioBlob } = useSpeech();

  const handleTranslate = async () => {
    if (!inputText.trim()) return;

    setIsLoading(true);
    try {
      const result = await textToSign(inputText);
      setSignTokens(result.tokens || []);
    } catch (err) {
      console.error('Translation error:', err);
      alert('Failed to translate text to signs');
    } finally {
      setIsLoading(false);
    }
  };

  const handleMicPress = async () => {
    startRecording();
  };

  const handleMicRelease = async () => {
    try {
        const blob = await stopRecording();
        if (!blob) return;

        const formData = new FormData();
        const file = new File([blob], "audio.webm", { type: "audio/webm" });
        formData.append("audio", file);

        const response = await fetch("http://localhost:8000/api/stt", {
            method: "POST",
            body: formData,
        });

        const result = await response.json();
        if (result.transcript) {
            setInputText(result.transcript);
        } else {
            alert("Could not recognize speech. Please try again.");
        }
    } catch (err) {
        console.error("STT error:", err);
        alert("Failed to recognize speech");
    }
  };

  return (
    <div className="p-6 space-y-6">
      <div className="bg-gray-800 rounded-lg p-6">
        <textarea
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          placeholder="Type text to translate to sign language..."
          className="w-full bg-navy-dark text-white p-4 rounded-lg text-lg mb-4 min-h-[100px]"
        />
        <div className="flex gap-2">
          <button
            onMouseDown={handleMicPress}
            onMouseUp={handleMicRelease}
            onTouchStart={handleMicPress}
            onTouchEnd={handleMicRelease}
            className={`flex-1 px-4 py-3 rounded-lg font-semibold transition-all ${
              isRecording
                ? 'bg-red-500 text-white animate-pulse'
                : 'bg-gray-700 text-white hover:bg-gray-600'
            }`}
          >
            {isRecording ? '🎤 Recording...' : '🎤 Hold to Record'}
          </button>
          <button
            onClick={handleTranslate}
            disabled={isLoading || !inputText.trim()}
            className="flex-1 bg-gold text-navy-dark px-4 py-3 rounded-lg font-semibold hover:bg-gold-light disabled:opacity-50"
          >
            {isLoading ? '⏳ Translating...' : '➡️ Translate'}
          </button>
        </div>
      </div>

      {signTokens.length > 0 && (
        <>
          <SignVideoPlayer tokens={signTokens} speed={playbackSpeed} />

          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center justify-between mb-4">
              <span className="text-white font-semibold">Playback Speed:</span>
              <div className="flex gap-2">
                {[0.5, 1.0, 1.5, 2.0].map((speed) => (
                  <button
                    key={speed}
                    onClick={() => setPlaybackSpeed(speed)}
                    className={`px-3 py-1 rounded ${
                      playbackSpeed === speed
                        ? 'bg-gold text-navy-dark'
                        : 'bg-gray-700 text-white hover:bg-gray-600'
                    }`}
                  >
                    {speed}x
                  </button>
                ))}
              </div>
            </div>
          </div>
        </>
      )}

      {signTokens.length === 0 && !isLoading && (
        <div className="bg-gray-800 rounded-lg p-12 text-center">
          <p className="text-gray-400 text-lg">
            Enter text above and click Translate to see sign language
          </p>
        </div>
      )}
    </div>
  );
}



