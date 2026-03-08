import React, { useEffect, useRef, useState } from 'react';
import Webcam from 'react-webcam';
import { useWebcam } from '../hooks/useWebcam';
import { recognizeFrame } from '../api/client';
import LandmarkOverlay from './LandmarkOverlay';

export default function WebcamFeed({ onPrediction }) {
  const { webcamRef, captureFrame, isReady, error } = useWebcam();
  const [landmarks, setLandmarks] = useState(null);
  const [handDetected, setHandDetected] = useState(false);
  const intervalRef = useRef(null);

  useEffect(() => {
    if (!isReady) return;

    intervalRef.current = setInterval(async () => {
      try {
        const frame = captureFrame();
        if (!frame) return;

        const result = await recognizeFrame(frame);

        if (!result.label || result.label === "") {
          setLandmarks(null);
          setHandDetected(false);
          onPrediction(null);
          return;
        }

        if (result.landmarks) {
          setLandmarks(result.landmarks);
          setHandDetected(true);
        } else {
          setLandmarks(null);
          setHandDetected(false);
        }

        onPrediction(result);
      } catch (err) {
        console.error('Recognition error:', err);
      }
    }, 800);

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [isReady, captureFrame, onPrediction]);

  if (error) {
    return (
      <div className="w-full h-full flex items-center justify-center bg-gray-900 rounded-lg">
        <p className="text-red-400">Camera Error: {error}</p>
      </div>
    );
  }

  return (
    <div className="relative w-full h-full rounded-lg overflow-hidden">
      <Webcam
        ref={webcamRef}
        audio={false}
        className={`w-full h-full object-cover ${
          handDetected ? 'ring-4 ring-green-500' : 'ring-4 ring-gray-500'
        }`}
        screenshotFormat="image/jpeg"
      />
      <LandmarkOverlay
        landmarks={landmarks}
        width={640}
        height={480}
      />
      <div className="absolute top-4 left-4 bg-black bg-opacity-70 px-3 py-1 rounded-full text-sm text-white">
        {isReady ? '📷 Camera Ready' : '⏳ Loading...'}
      </div>
      <div className="absolute bottom-4 left-4">
        {handDetected ? (
          <span className="bg-green-500 text-white px-3 py-1 rounded-full text-sm font-medium">
            ✋ Hand Detected
          </span>
        ) : (
          <span className="bg-gray-500 text-white px-3 py-1 rounded-full text-sm font-medium">
            👋 Show Hand
          </span>
        )}
      </div>
    </div>
  );
}


