import React, { useState, useEffect } from 'react';

const BACKEND_URL = "http://localhost:8000";

export default function SignVideoPlayer({ tokens, speed = 1.0 }) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(true);

  useEffect(() => {
    if (!isPlaying || !tokens || tokens.length === 0) return;

    const delay = 2000 / speed;
    const timer = setTimeout(() => {
      setCurrentIndex((prev) => (prev + 1) % tokens.length);
    }, delay);

    return () => clearTimeout(timer);
  }, [currentIndex, isPlaying, tokens, speed]);

  if (!tokens || tokens.length === 0) {
    return (
      <div className="w-full h-64 bg-gray-800 rounded-lg flex items-center justify-center">
        <p className="text-gray-400">No signs to display</p>
      </div>
    );
  }

  const currentToken = tokens[currentIndex];

  return (
    <div className="w-full">
      <div className="bg-gray-800 rounded-lg p-6 mb-4 min-h-[300px] flex flex-col items-center justify-center">
        {currentToken.type === 'word_sign' && currentToken.video_url && (
          <div className="w-full max-w-md">
            {currentToken.video_url.endsWith('.gif') ? (
              <img
                src={`${BACKEND_URL}${currentToken.video_url}`}
                alt={currentToken.word}
                className="w-full rounded-lg"
              />
            ) : (
              <video
                src={`${BACKEND_URL}${currentToken.video_url}`}
                autoPlay
                loop
                className="w-full rounded-lg"
              />
            )}
          </div>
        )}

        {currentToken.type === 'spelled' && currentToken.letters && (
          <div className="flex flex-wrap gap-4 justify-center">
            {currentToken.letters.map((letter, idx) => (
              <div
                key={idx}
                className={`p-4 rounded-lg ${
                  idx === currentIndex % currentToken.letters.length
                    ? 'bg-gold'
                    : 'bg-gray-700'
                }`}
              >
                {letter.image_url ? (
                  <img
                    src={`${BACKEND_URL}${letter.image_url}`}
                    alt={letter.letter}
                    className="w-16 h-16 object-contain"
                  />
                ) : (
                  <span className="text-4xl font-bold">{letter.letter}</span>
                )}
              </div>
            ))}
          </div>
        )}

        {currentToken.type === 'unknown' && (
          <div className="text-center">
            <div className="text-6xl mb-4">?</div>
            <p className="text-gray-400 mb-4">Unknown word: {currentToken.word}</p>
            <button className="bg-gold text-navy-dark px-4 py-2 rounded font-semibold">
              Teach System
            </button>
          </div>
        )}

        <p className="text-xl font-semibold text-white mt-4">
          {currentToken.word}
        </p>
      </div>

      <div className="flex items-center justify-center gap-2 mb-4">
        {tokens.map((_, idx) => (
          <div
            key={idx}
            className={`w-2 h-2 rounded-full ${
              idx === currentIndex ? 'bg-gold' : 'bg-gray-600'
            }`}
          />
        ))}
      </div>

      <div className="flex items-center justify-center gap-4">
        <button
          onClick={() => setIsPlaying(!isPlaying)}
          className="bg-gray-700 text-white px-4 py-2 rounded hover:bg-gray-600"
        >
          {isPlaying ? '⏸️ Pause' : '▶️ Play'}
        </button>
        <button
          onClick={() => setCurrentIndex(0)}
          className="bg-gray-700 text-white px-4 py-2 rounded hover:bg-gray-600"
        >
          ⏮️ Replay
        </button>
      </div>
    </div>
  );
}



