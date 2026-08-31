import React, { useRef, useEffect, useState } from 'react';
import { Turn, Citation, MoodPoint } from '../types';
import { WaveformVisualizer } from './WaveformVisualizer';
import {
  Play, Pause, RotateCcw, RotateCw,
  Bookmark, CheckCheck, Volume2
} from 'lucide-react';

interface AudioTranscriptSyncProps {
  audioUrl: string;
  turns: Turn[];
  citations: Citation[];
  moodPoints?: MoodPoint[];
  currentTimeMs: number;
  onTimeUpdate: (ms: number) => void;
  seekTimeMs?: number;
}

export const AudioTranscriptSync: React.FC<AudioTranscriptSyncProps> = ({
  audioUrl,
  turns,
  citations,
  moodPoints = [],
  currentTimeMs,
  onTimeUpdate,
  seekTimeMs,
}) => {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [playbackRate, setPlaybackRate] = useState(1.0);
  const [duration, setDuration] = useState(0);
  const activeTurnRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (seekTimeMs !== undefined && audioRef.current) {
      audioRef.current.currentTime = seekTimeMs / 1000;
      if (!isPlaying) {
        audioRef.current.play().catch(() => {});
        setIsPlaying(true);
      }
    }
  }, [seekTimeMs]);

  useEffect(() => {
    if (activeTurnRef.current) {
      activeTurnRef.current.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  }, [currentTimeMs]);

  const togglePlay = () => {
    if (!audioRef.current) return;
    if (isPlaying) {
      audioRef.current.pause();
      setIsPlaying(false);
    } else {
      audioRef.current.play().catch(() => {});
      setIsPlaying(true);
    }
  };

  const handleTimeUpdate = () => {
    if (!audioRef.current) return;
    const ms = Math.round(audioRef.current.currentTime * 1000);
    onTimeUpdate(ms);
  };

  const handleSeek = (ms: number) => {
    if (audioRef.current) {
      audioRef.current.currentTime = ms / 1000;
    }
  };

  const skipSeconds = (seconds: number) => {
    if (audioRef.current) {
      audioRef.current.currentTime = Math.max(0, Math.min(duration, audioRef.current.currentTime + seconds));
    }
  };

  const changeSpeed = () => {
    if (!audioRef.current) return;
    const speeds = [1.0, 1.25, 1.5, 2.0];
    const nextIdx = (speeds.indexOf(playbackRate) + 1) % speeds.length;
    const nextSpeed = speeds[nextIdx];
    audioRef.current.playbackRate = nextSpeed;
    setPlaybackRate(nextSpeed);
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs < 10 ? '0' : ''}${secs}`;
  };

  return (
    <div className="apple-glass rounded-3xl overflow-hidden flex flex-col h-[600px] shadow-sm">
      <audio
        ref={audioRef}
        src={audioUrl}
        onTimeUpdate={handleTimeUpdate}
        onLoadedMetadata={() => audioRef.current && setDuration(audioRef.current.duration)}
        onEnded={() => setIsPlaying(false)}
      />

      {/* Studio Waveform & Player Header */}
      <div className="p-5 border-b border-[rgba(120,110,95,0.12)] bg-[#eeeae0] space-y-4">
        
        {/* Waveform Scrubber with Marker Anchors */}
        <WaveformVisualizer
          currentTimeMs={currentTimeMs}
          durationMs={duration * 1000 || 1}
          onSeek={handleSeek}
          citations={citations}
          moodPoints={moodPoints}
        />

        {/* Transport Controls */}
        <div className="flex items-center justify-between gap-4">
          
          <div className="flex items-center gap-3">
            {/* Play/Pause Button */}
            <button
              onClick={togglePlay}
              className="w-10 h-10 rounded-full bg-stone-900 text-[#faf8f4] flex items-center justify-center font-bold shadow-md shadow-stone-900/20 apple-btn-active transition-all"
            >
              {isPlaying ? <Pause className="w-4 h-4 fill-[#faf8f4]" /> : <Play className="w-4 h-4 fill-[#faf8f4] ml-0.5" />}
            </button>

            {/* Skip Controls */}
            <button
              onClick={() => skipSeconds(-5)}
              className="p-2 rounded-full hover:bg-[#ded8cb] text-stone-600 hover:text-stone-900 transition-all apple-btn-active"
              title="Rewind 5s"
            >
              <RotateCcw className="w-4 h-4" />
            </button>
            <button
              onClick={() => skipSeconds(5)}
              className="p-2 rounded-full hover:bg-[#ded8cb] text-stone-600 hover:text-stone-900 transition-all apple-btn-active"
              title="Forward 5s"
            >
              <RotateCw className="w-4 h-4" />
            </button>

            {/* Speed Selector */}
            <button
              onClick={changeSpeed}
              className="px-2.5 py-1 rounded-full bg-[#faf8f4] hover:bg-[#ded8cb] text-xs font-semibold text-stone-700 border border-[rgba(120,110,95,0.18)] tabular-nums apple-btn-active shadow-2xs"
            >
              {playbackRate}×
            </button>
          </div>

          {/* Time Display */}
          <div className="flex items-center gap-2 font-mono text-xs text-stone-500 tabular-nums">
            <span className="text-stone-900 font-bold">{formatTime(currentTimeMs / 1000)}</span>
            <span>/</span>
            <span>{formatTime(duration)}</span>
          </div>

        </div>

      </div>

      {/* WhatsApp Message Flow Header */}
      <div className="bg-[#f0ece1] px-5 py-2 border-b border-[rgba(120,110,95,0.1)] flex items-center justify-between text-[11px] text-stone-600">
        <span className="font-semibold flex items-center gap-1.5">
          💬 Spoken Conversation Transcript (WhatsApp Mode)
        </span>
        <span className="text-[10px] bg-[#faf8f4] px-2 py-0.5 rounded-full border border-[rgba(120,110,95,0.15)] font-medium">
          Click any message to jump audio
        </span>
      </div>

      {/* WhatsApp-Style Conversational Messages Area */}
      <div className="flex-1 overflow-y-auto p-5 space-y-4 bg-[#f8f5ee] background-chat">
        
        {/* Date / Security Header */}
        <div className="text-center my-2">
          <span className="text-[10px] uppercase font-bold tracking-wider px-3 py-1 rounded-full bg-[#eeeae0] text-stone-600 border border-[rgba(120,110,95,0.15)] shadow-2xs">
            🔒 Synchronized Telephony Recording • Stereo Diarized
          </span>
        </div>

        {turns.length === 0 ? (
          <div className="py-24 text-center text-xs text-stone-400">
            No spoken turns recorded for this conversation.
          </div>
        ) : (
          (() => {
            const activeTurnIndex = turns.findIndex(
              (t) => currentTimeMs >= t.start_ms && currentTimeMs < t.end_ms
            );

            return turns.map((turn) => {
              const isAgent = turn.speaker === 'agent';
              const isCurrent = turn.turn_index === activeTurnIndex;
              const matchingCitation = citations.find(c => c.turn_index === turn.turn_index);
              const timeStr = formatTime(turn.start_ms / 1000);

              return (
                <div
                  key={turn.turn_index}
                  ref={isCurrent ? activeTurnRef : null}
                  className={`flex w-full ${isAgent ? 'justify-start' : 'justify-end'}`}
                >
                {/* WhatsApp Message Bubble */}
                <div
                  onClick={() => handleSeek(turn.start_ms)}
                  className={`relative max-w-[82%] sm:max-w-[75%] p-3.5 shadow-sm cursor-pointer transition-all select-none ${
                    isAgent
                      ? 'bg-white rounded-2xl rounded-tl-xs border border-[rgba(120,110,95,0.15)]'
                      : 'bg-[#e7f8e8] rounded-2xl rounded-tr-xs border border-[#bbf7d0]'
                  } ${
                    isCurrent
                      ? 'ring-2 ring-emerald-700 shadow-md scale-[1.01]'
                      : 'hover:border-emerald-700/50'
                  }`}
                >
                  
                  {/* Sender Header */}
                  <div className="flex items-center justify-between gap-3 text-xs mb-1">
                    <div className="flex items-center gap-1.5">
                      <span className={`font-bold text-[11px] ${isAgent ? 'text-emerald-900' : 'text-emerald-950'}`}>
                        {isAgent ? '👤 Representative' : '🧑‍💼 Customer'}
                      </span>
                      <span className="text-[10px] text-stone-400 font-mono">
                        Turn #{turn.turn_index}
                      </span>
                    </div>

                    {isCurrent && (
                      <span className="flex items-center gap-1 text-[10px] font-bold text-emerald-800 bg-emerald-100 px-2 py-0.5 rounded-full animate-pulse">
                        <Volume2 className="w-2.5 h-2.5" /> Speaking
                      </span>
                    )}
                  </div>

                  {/* Cited Evidence Banner if quoted */}
                  {matchingCitation && (
                    <div className="mb-2 p-1.5 rounded-lg bg-amber-50 border-l-2 border-amber-600 text-[10px] text-amber-950 flex items-center gap-1.5">
                      <Bookmark className="w-3 h-3 text-amber-700 shrink-0" />
                      <span className="font-semibold">AI Citation ({matchingCitation.analysis_field})</span>
                    </div>
                  )}

                  {/* Spoken Text Line by Line */}
                  <p className="text-xs text-stone-900 leading-relaxed font-sans pr-14">
                    {turn.text}
                  </p>

                  {/* WhatsApp Timestamp & Read Status (Bottom Right) */}
                  <div className="absolute bottom-1.5 right-2.5 flex items-center gap-1 text-[10px] text-stone-500 font-mono tabular-nums">
                    <span>{timeStr}</span>
                    <CheckCheck className={`w-3.5 h-3.5 ${isCurrent ? 'text-emerald-700' : 'text-stone-400'}`} />
                  </div>

                </div>
              </div>
            );
          });
        })()
      )}
    </div>

    </div>
  );
};
