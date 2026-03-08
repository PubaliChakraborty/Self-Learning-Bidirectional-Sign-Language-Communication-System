import React, { useEffect } from 'react';
import { useAppStore } from './store/appStore';
import Navbar from './components/Navbar';
import SignToText from './components/SignToText';
import TextToSign from './components/TextToSign';
import { checkHealth, getVocabulary } from './api/client';

function App() {
  const {
    mode,
    setModelsLoaded,
    setVocabularyCount,
    setFeedbackCount,
    modelsLoaded,
    vocabularyCount,
    feedbackCount,
  } = useAppStore();

  useEffect(() => {
    const initialize = async () => {
      try {
        const health = await checkHealth();
        setModelsLoaded(health.cnn_loaded && health.sgd_loaded);

        const vocab = await getVocabulary();
        setVocabularyCount(vocab.total || 0);
      } catch (err) {
        console.error('Initialization error:', err);
        setModelsLoaded(false);
      }
    };

    initialize();
  }, [setModelsLoaded, setVocabularyCount]);

  return (
    <div className="min-h-screen" style={{ background: '#0f1923' }}>
      <Navbar />

      {!modelsLoaded && (
        <div className="bg-yellow-600 text-black px-6 py-3 text-center font-semibold">
          ⚠️ Models not found. Please run training scripts first.
        </div>
      )}

      <main>
        {mode === 'sign-to-text' && <SignToText />}
        {mode === 'text-to-sign' && <TextToSign />}
      </main>

      <footer className="bg-navy-dark text-gray-400 px-6 py-3 text-sm flex items-center justify-between">
        <div className="flex items-center gap-4">
          <span>
            {modelsLoaded ? '🟢 Models Ready' : '🔴 Models Not Loaded — Run training scripts'}
          </span>
          <span>Vocabulary: {vocabularyCount} signs</span>
          <span>Feedback: {feedbackCount} samples</span>
        </div>
      </footer>
    </div>
  );
}

export default App;



