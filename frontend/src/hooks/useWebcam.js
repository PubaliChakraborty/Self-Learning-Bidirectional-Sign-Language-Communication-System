import { useEffect, useRef, useState, useCallback } from "react";

export function useWebcam() {
  const webcamRef = useRef(null);
  const [isReady, setIsReady] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    const interval = setInterval(() => {
      if (webcamRef.current && webcamRef.current.video && webcamRef.current.video.readyState === 4) {
        setIsReady(true);
        clearInterval(interval);
      }
    }, 500);
    return () => clearInterval(interval);
  }, []);

  const captureFrame = useCallback(() => {
    if (!webcamRef.current) {
      setError("Webcam not ready");
      return null;
    }
    const imageSrc = webcamRef.current.getScreenshot();
    if (!imageSrc) {
      setError("Failed to capture frame");
      return null;
    }
    return imageSrc;
  }, []);

  return {
    webcamRef,
    captureFrame,
    isReady,
    error,
  };
}




