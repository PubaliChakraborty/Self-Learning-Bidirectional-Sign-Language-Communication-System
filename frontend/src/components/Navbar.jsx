import React from 'react';
import { useAppStore } from '../store/appStore';

export default function Navbar() {
  const { mode, setMode, vocabularyCount, feedbackCount } = useAppStore();

  return (
    <nav className="flex items-center justify-between px-6 h-16 bg-navy">
      <div className="flex items-center">
        <span className="text-2xl font-bold text-gold">🤟 SignBridge</span>
      </div>

      <div className="flex items-center gap-2">
        <button
          onClick={() => setMode('sign-to-text')}
          className={`px-4 py-2 rounded-lg font-medium transition-all ${
            mode === 'sign-to-text'
              ? 'bg-gold text-navy-dark'
              : 'bg-transparent text-white hover:bg-navy-dark'
          }`}
        >
          Sign → Text
        </button>
        <button
          onClick={() => setMode('text-to-sign')}
          className={`px-4 py-2 rounded-lg font-medium transition-all ${
            mode === 'text-to-sign'
              ? 'bg-gold text-navy-dark'
              : 'bg-transparent text-white hover:bg-navy-dark'
          }`}
        >
          Text → Sign
        </button>
      </div>

      <div className="flex items-center gap-4">
        <span className="text-sm text-gray-400">
          📚 Vocab: <span className="text-white font-semibold">{vocabularyCount}</span>
        </span>
        <span className="text-sm text-gray-400">
          💬 Feedback: <span className="text-white font-semibold">{feedbackCount}</span>
        </span>
      </div>
    </nav>
  );
}



