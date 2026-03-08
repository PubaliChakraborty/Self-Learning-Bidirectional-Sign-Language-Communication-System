import React from 'react';

export default function ConfidenceBar({ confidence }) {
  const percentage = Math.round(confidence * 100);
  
  let barColor = '#ef4444';
  if (percentage >= 80) {
    barColor = '#22c55e';
  } else if (percentage >= 65) {
    barColor = '#eab308';
  }

  return (
    <div className="w-full bg-gray-700 rounded-full h-8 overflow-hidden relative">
      <div
        className="h-full transition-all duration-300 ease-in-out flex items-center justify-center"
        style={{
          width: `${percentage}%`,
          backgroundColor: barColor,
        }}
      >
        <span className="text-sm font-bold text-white">
          {percentage}%
        </span>
      </div>
    </div>
  );
}



