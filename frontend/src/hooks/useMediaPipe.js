import { useEffect, useRef, useState, useCallback } from "react";
import { Hands } from "@mediapipe/hands";

export function useMediaPipe() {
  const [landmarks, setLandmarks] = useState([]);
  const [isHandDetected, setIsHandDetected] = useState(false);
  const handsRef = useRef(null);

  useEffect(() => {
    const hands = new Hands({
      locateFile: (file) =>
        `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`,
    });

    hands.setOptions({
      maxNumHands: 1,
      modelComplexity: 1,
      minDetectionConfidence: 0.7,
      minTrackingConfidence: 0.5,
    });

    hands.onResults((results) => {
      if (results.multiHandLandmarks && results.multiHandLandmarks.length > 0) {
        const hand = results.multiHandLandmarks[0];
        const pts = hand.map((lm) => ({ x: lm.x, y: lm.y }));
        setLandmarks(pts);
        setIsHandDetected(true);
      } else {
        setLandmarks([]);
        setIsHandDetected(false);
      }
    });

    handsRef.current = hands;

    return () => {
      hands.close();
      handsRef.current = null;
    };
  }, []);

  const processFrame = useCallback((videoElement) => {
    if (!handsRef.current || !videoElement) return;
    try {
      handsRef.current.send({ image: videoElement });
    } catch (e) {
      // swallow processing errors to avoid console noise
    }
  }, []);

  return {
    landmarks,
    isHandDetected,
    processFrame,
  };
}




