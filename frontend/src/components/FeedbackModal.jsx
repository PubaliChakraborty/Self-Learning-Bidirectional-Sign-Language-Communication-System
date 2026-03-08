import React, { useState, useEffect } from 'react';
import { submitFeedback, getVocabulary } from '../api/client';
import { useAppStore } from '../store/appStore';

export default function FeedbackModal({ imageBase64, onSubmit, onDismiss }) {
  const [selectedLabel, setSelectedLabel] = useState('');
  const [customLabel, setCustomLabel] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [message, setMessage] = useState('');
  const [vocabulary, setVocabulary] = useState([]);

  useEffect(() => {
    loadVocabulary();
  }, []);

  const loadVocabulary = async () => {
    try {
      const data = await getVocabulary();
      const allLabels = [
        ...(data.letters || []),
        ...(data.gestures || []),
        ...(data.custom || [])
      ];
      setVocabulary(allLabels);
    } catch (err) {
      console.error('Failed to load vocabulary:', err);
    }
  };

  const handleSubmit = async () => {
    const label = customLabel.trim() || selectedLabel;
    if (!label) {
      alert('Please select or enter a label');
      return;
    }

    setIsSubmitting(true);
    try {
      const result = await submitFeedback(imageBase64, label);
      setMessage('✅ Model Updated Instantly!');
      
      if (onSubmit) {
        onSubmit(result);
      }

      setTimeout(() => {
        onDismiss();
      }, 2000);
    } catch (err) {
      setMessage('❌ Error: ' + (err.message || 'Failed to update model'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50">
      <div className="bg-navy rounded-lg p-6 max-w-md w-full mx-4">
        <h2 className="text-2xl font-bold text-white mb-4">
          Help Us Improve! 🤔
        </h2>

        {imageBase64 && (
          <div className="mb-4">
            <img
              src={`data:image/jpeg;base64,${imageBase64}`}
              alt="Captured frame"
              className="w-full rounded-lg"
            />
          </div>
        )}

        <p className="text-white mb-4">What sign is this?</p>

        <select
          value={selectedLabel}
          onChange={(e) => setSelectedLabel(e.target.value)}
          className="w-full bg-gray-700 text-white p-2 rounded mb-4"
        >
          <option value="">Select from known labels...</option>
          {vocabulary.map((label) => (
            <option key={label} value={label}>
              {label}
            </option>
          ))}
        </select>

        <input
          type="text"
          value={customLabel}
          onChange={(e) => setCustomLabel(e.target.value)}
          placeholder="Or type new label"
          className="w-full bg-gray-700 text-white p-2 rounded mb-4"
        />

        {message && (
          <p className={`mb-4 ${message.includes('✅') ? 'text-green-400' : 'text-red-400'}`}>
            {message}
          </p>
        )}

        <div className="flex gap-2">
          <button
            onClick={handleSubmit}
            disabled={isSubmitting}
            className="flex-1 bg-gold text-navy-dark px-4 py-2 rounded font-semibold hover:bg-gold-light disabled:opacity-50"
          >
            {isSubmitting ? '⏳ Updating...' : '✅ Submit'}
          </button>
          <button
            onClick={onDismiss}
            className="flex-1 bg-gray-600 text-white px-4 py-2 rounded font-semibold hover:bg-gray-500"
          >
            Skip
          </button>
        </div>
      </div>
    </div>
  );
}



