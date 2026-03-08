import React from 'react';

const HAND_CONNECTIONS = [
  [0,1],[1,2],[2,3],[3,4],
  [0,5],[5,6],[6,7],[7,8],
  [0,9],[9,10],[10,11],[11,12],
  [0,13],[13,14],[14,15],[15,16],
  [0,17],[17,18],[18,19],[19,20],
  [5,9],[9,13],[13,17]
];

export default function LandmarkOverlay({ landmarks, width, height }) {
  if (!landmarks || landmarks.length === 0) return null;

  return (
    <svg
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width: '100%',
        height: '100%',
        pointerEvents: 'none',
      }}
      viewBox={`0 0 ${width} ${height}`}
      preserveAspectRatio="none"
    >
      {HAND_CONNECTIONS.map(([a, b], i) => {
        const lmA = landmarks[a];
        const lmB = landmarks[b];
        if (!lmA || !lmB) return null;
        return (
          <line
            key={i}
            x1={lmA.x * width}
            y1={lmA.y * height}
            x2={lmB.x * width}
            y2={lmB.y * height}
            stroke="#00FF00"
            strokeWidth="2"
            opacity="0.8"
          />
        );
      })}
      {landmarks.map((lm, i) => (
        <circle
          key={i}
          cx={lm.x * width}
          cy={lm.y * height}
          r="4"
          fill="#FF0000"
          opacity="0.9"
        />
      ))}
    </svg>
  );
}
