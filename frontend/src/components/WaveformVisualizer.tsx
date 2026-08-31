import React, { useMemo } from 'react';
import { Citation, MoodPoint } from '../types';

interface WaveformVisualizerProps {
  currentTimeMs: number;
  durationMs: number;
  onSeek: (ms: number) => void;
  citations: Citation[];
  moodPoints: MoodPoint[];
}

export const WaveformVisualizer: React.FC<WaveformVisualizerProps> = ({
  currentTimeMs,
  durationMs,
  onSeek,
  citations,
  moodPoints,
}) => {
  const barsCount = 64;

  const bars = useMemo(() => {
    const arr: number[] = [];
    for (let i = 0; i < barsCount; i++) {
      const base = Math.sin((i / barsCount) * Math.PI) * 0.5 + 0.35;
      const noise = (Math.sin(i * 1.7) * 0.2 + Math.cos(i * 3.1) * 0.15);
      const height = Math.max(0.18, Math.min(1.0, base + noise));
      arr.push(height);
    }
    return arr;
  }, [barsCount]);

  const progress = durationMs > 0 ? currentTimeMs / durationMs : 0;

  const handleClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const ratio = Math.max(0, Math.min(1, clickX / rect.width));
    onSeek(ratio * durationMs);
  };

  return (
    <div className="relative w-full h-14 select-none group cursor-pointer" onClick={handleClick}>
      
      {/* Waveform Bars Container */}
      <div className="absolute inset-0 flex items-center justify-between gap-[2px] px-1">
        {bars.map((height, i) => {
          const barProgress = i / barsCount;
          const isPlayed = barProgress <= progress;

          return (
            <div
              key={i}
              className="flex-1 flex items-center justify-center h-full"
            >
              <div
                style={{ height: `${height * 100}%` }}
                className={`w-full max-w-[4px] rounded-full transition-colors duration-75 ${
                  isPlayed
                    ? 'bg-emerald-800 shadow-[0_0_8px_rgba(45,90,67,0.4)]'
                    : 'bg-stone-300 group-hover:bg-stone-400'
                }`}
              />
            </div>
          );
        })}
      </div>

      {/* Citation Markers */}
      {citations.map((cit, idx) => {
        const markerPos = durationMs > 0 ? (cit.timestamp_ms / durationMs) * 100 : 0;
        return (
          <div
            key={idx}
            style={{ left: `${markerPos}%` }}
            className="absolute top-0 bottom-0 w-[2px] bg-emerald-700 pointer-events-none group-hover:opacity-100 opacity-80 transition-opacity"
            title={`Citation: ${cit.analysis_field}`}
          >
            <div className="w-1.5 h-1.5 -ml-[2px] rounded-full bg-emerald-700 shadow-xs" />
          </div>
        );
      })}

      {/* Sentiment Shift Marker */}
      {moodPoints.filter(m => m.is_shift_point).map((shift, idx) => {
        const markerPos = durationMs > 0 ? (shift.timestamp_ms / durationMs) * 100 : 0;
        return (
          <div
            key={`shift-${idx}`}
            style={{ left: `${markerPos}%` }}
            className="absolute top-0 bottom-0 w-[2px] bg-orange-600 pointer-events-none"
            title="Sentiment Shift Point"
          >
            <div className="w-2 h-2 -ml-[3px] rounded-full bg-orange-600 shadow-sm animate-ping opacity-80" />
          </div>
        );
      })}

    </div>
  );
};
