import React, { useState, useEffect } from 'react';
import { CallDetail } from '../types';
import { getCallDetail, submitFeedback, triggerCouncil } from '../api';
import { DualMoodTimeline } from './DualMoodTimeline';
import { AudioTranscriptSync } from './AudioTranscriptSync';
import {
  ArrowLeft, CheckCircle2, AlertTriangle,
  ThumbsUp, ThumbsDown, ShieldCheck,
  Scale, Bot, Volume2
} from 'lucide-react';

interface PerCallInspectorProps {
  callId: string;
  onBack: () => void;
}

export const PerCallInspector: React.FC<PerCallInspectorProps> = ({
  callId,
  onBack,
}) => {
  const [call, setCall] = useState<CallDetail | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [currentTimeMs, setCurrentTimeMs] = useState<number>(0);
  const [seekTimeMs, setSeekTimeMs] = useState<number | undefined>(undefined);
  const [councilLoading, setCouncilLoading] = useState(false);
  const [feedbackSent, setFeedbackSent] = useState<string | null>(null);

  useEffect(() => {
    loadCall();
  }, [callId]);

  const loadCall = async () => {
    setLoading(true);
    try {
      const data = await getCallDetail(callId);
      setCall(data);
    } catch (e) {
      console.error('Failed to load call detail', e);
    } finally {
      setLoading(false);
    }
  };

  const handleSeek = (ms: number) => {
    setSeekTimeMs(ms);
  };

  const handleCouncilReview = async () => {
    setCouncilLoading(true);
    try {
      const res = await triggerCouncil(callId);
      alert(`Council consensus synthesized from 3 frontier models!\n\nVerdict: ${JSON.stringify(res.consensus?.summary || res, null, 2)}`);
      await loadCall();
    } catch (e) {
      alert(`Council deliberation error: ${e}`);
    } finally {
      setCouncilLoading(false);
    }
  };

  const handleCorrection = async (field: string, newValue: string) => {
    try {
      await submitFeedback(callId, field, '', newValue, 'lead_qa_manager');
      setFeedbackSent(field);
      setTimeout(() => setFeedbackSent(null), 3000);
    } catch (e) {
      console.error(e);
    }
  };

  if (loading) {
    return (
      <div className="py-32 text-center text-stone-500 text-sm animate-pulse">
        Loading call recording, transcript, and verified evidence...
      </div>
    );
  }

  if (!call) {
    return (
      <div className="py-20 text-center space-y-4">
        <p className="text-stone-500 text-sm">Call recording not found.</p>
        <button onClick={onBack} className="text-xs text-emerald-900 font-bold hover:underline apple-btn-active">
          ← Return to All Calls
        </button>
      </div>
    );
  }

  const analysis = call.analysis;
  const wordCount = analysis?.summary ? analysis.summary.trim().split(/\s+/).length : 0;

  return (
    <div className="space-y-6 animate-apple-in">
      
      {/* Top Header */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[rgba(120,110,95,0.15)] pb-4">
        <div className="flex items-center gap-3">
          <button
            onClick={onBack}
            className="flex items-center gap-1.5 px-3 py-2 rounded-2xl bg-[#faf8f4] border border-[rgba(120,110,95,0.2)] text-stone-700 hover:text-stone-900 font-bold text-xs transition-all apple-btn-active shadow-2xs"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Back to Queue</span>
          </button>

          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-lg font-bold text-stone-900 tracking-tight">{call.customer_name}</h1>
              <span className="text-xs text-stone-400 font-mono">({call.call_id})</span>
            </div>
            <p className="text-xs text-stone-500">Handled by Representative: <strong className="text-stone-800">{call.agent_name}</strong></p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-3">
          <button
            onClick={handleCouncilReview}
            disabled={councilLoading}
            className="flex items-center gap-1.5 px-4 py-2 rounded-full bg-emerald-100/90 hover:bg-emerald-200 text-emerald-950 border border-emerald-300 font-bold text-xs transition-all disabled:opacity-50 apple-btn-active shadow-2xs"
          >
            <Bot className="w-3.5 h-3.5 text-emerald-800" />
            <span>{councilLoading ? 'Deliberating...' : 'Multi-Model AI Council'}</span>
          </button>

          {analysis && (
            <div className="flex items-center gap-2">
              <span className="text-xs text-stone-500 font-medium">Quality Risk:</span>
              <span className={`text-xs font-extrabold px-3 py-1 rounded-full tabular-nums border ${
                analysis.attention_score >= 70
                  ? 'bg-orange-600 text-white border-orange-700 shadow-2xs'
                  : analysis.attention_score >= 40
                  ? 'bg-amber-100 text-amber-950 border-amber-300'
                  : 'bg-emerald-100 text-emerald-950 border-emerald-300'
              }`}>
                {analysis.attention_score} / 100
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Overview Cards */}
      {analysis && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          
          {/* Card 1: What Happened (Summary) */}
          <div className="apple-glass p-6 rounded-3xl lg:col-span-2 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="text-[11px] font-bold uppercase tracking-wider text-stone-500">What Happened (Summary)</span>
                <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-900 border border-emerald-300 tabular-nums">
                  {wordCount} / 40 Words Hard Cap
                </span>
              </div>
              <span className="text-xs font-bold uppercase tracking-wider text-stone-700 bg-[#eae5db] px-3 py-1 rounded-full border border-[rgba(120,110,95,0.15)]">
                {analysis.issue_category.replace(/_/g, ' ')}
              </span>
            </div>

            <p className="text-base font-medium text-stone-800 leading-relaxed font-serif">
              "{analysis.summary}"
            </p>

            <div className="pt-3 border-t border-[rgba(120,110,95,0.12)] flex flex-wrap items-center justify-between gap-3 text-xs">
              <div className="flex items-center gap-2">
                <span className="text-stone-500">Customer Intent:</span>
                <span className="text-stone-900 font-bold">{analysis.intent}</span>
              </div>
              <div>
                {analysis.resolved ? (
                  <span className="inline-flex items-center gap-1.5 text-emerald-900 font-bold bg-emerald-100 px-2.5 py-0.5 rounded-full border border-emerald-300">
                    <CheckCircle2 className="w-4 h-4 text-emerald-700" /> Resolved on Call
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1.5 text-orange-950 font-bold bg-orange-100 px-2.5 py-0.5 rounded-full border border-orange-300">
                    <AlertTriangle className="w-4 h-4 text-orange-700" /> Left Unresolved / Escalated
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* Card 2: Why Score is High */}
          <div className="apple-glass p-6 rounded-3xl space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold uppercase tracking-wider text-stone-500">Why Attention is Needed</span>
              <Scale className="w-4 h-4 text-stone-400" />
            </div>

            <div className="space-y-2 text-xs">
              {Object.entries(analysis.attention_breakdown || {}).map(([key, val]) => (
                <div key={key} className="flex items-center justify-between">
                  <span className="text-stone-600 capitalize">{key.replace(/_/g, ' ')}</span>
                  <span className={`font-mono font-bold tabular-nums ${val > 0 ? 'text-orange-800' : 'text-stone-400'}`}>
                    +{val} pts
                  </span>
                </div>
              ))}
            </div>

            <div className="pt-2.5 border-t border-[rgba(120,110,95,0.12)] text-[11px] text-stone-500">
              Primary Cause: <strong className="text-stone-900">{analysis.primary_reason}</strong>
            </div>
          </div>

        </div>
      )}

      {/* Dual Mood Timeline */}
      <DualMoodTimeline
        moodTimeline={call.mood_timeline}
        onSeek={handleSeek}
      />

      {/* Main Grid: Waveform & Transcript Sync + Grounded Evidence */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        
        {/* Left 2 Cols: Spoken Audio & Interactive Transcript */}
        <div className="lg:col-span-2">
          <AudioTranscriptSync
            audioUrl={call.audio_url}
            turns={call.turns}
            citations={analysis?.citations || []}
            moodPoints={call.mood_timeline || []}
            currentTimeMs={currentTimeMs}
            onTimeUpdate={setCurrentTimeMs}
            seekTimeMs={seekTimeMs}
          />
        </div>

        {/* Right 1 Col: Grounded Citations (Proof) & Calibration */}
        <div className="space-y-4">
          
          {/* Grounded Citation Evidence Panel */}
          <div className="apple-glass p-5 rounded-3xl space-y-3.5">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-700" />
                <h3 className="text-xs font-bold uppercase tracking-wider text-stone-900">Spoken Proof (Citations)</h3>
              </div>
              <span className="text-[10px] font-bold text-stone-600 bg-[#eae5db] px-2 py-0.5 rounded-full border border-[rgba(120,110,95,0.15)]">
                Verified Match ≥ 85%
              </span>
            </div>

            <p className="text-[11px] text-stone-500 leading-relaxed">
              Every judgment links directly to spoken words. Click <strong>"Play Quote"</strong> to hear the exact moment.
            </p>

            <div className="space-y-2.5">
              {analysis?.citations && analysis.citations.length > 0 ? (
                analysis.citations.map((cit, idx) => (
                  <div
                    key={idx}
                    onClick={() => handleSeek(cit.timestamp_ms)}
                    className="p-3.5 rounded-2xl bg-[#faf8f4] hover:bg-[#f2eee5] border border-[rgba(120,110,95,0.18)] hover:border-[rgba(120,110,95,0.35)] cursor-pointer transition-all space-y-1.5 apple-btn-active shadow-2xs"
                  >
                    <div className="flex items-center justify-between text-[10px]">
                      <span className="font-bold uppercase tracking-wider text-amber-900">{cit.analysis_field}</span>
                      <span className="text-stone-400 font-mono">Turn #{cit.turn_index} • {(cit.timestamp_ms / 1000).toFixed(1)}s</span>
                    </div>
                    <p className="text-xs text-stone-800 font-serif italic leading-relaxed">
                      "{cit.quoted_text}"
                    </p>
                    <div className="flex items-center justify-between text-[10px] text-stone-500 pt-1">
                      <span className="text-emerald-800 font-bold">Accuracy: {Math.round(cit.match_score * 100)}%</span>
                      <span className="flex items-center gap-1 text-stone-900 font-bold">
                        <Volume2 className="w-3.5 h-3.5 text-stone-900" /> Play Spoken Quote
                      </span>
                    </div>
                  </div>
                ))
              ) : (
                <div className="py-8 text-center text-xs text-stone-400">
                  No citations recorded.
                </div>
              )}
            </div>
          </div>

          {/* Self-Learning Manager Feedback Loop */}
          <div className="apple-glass p-5 rounded-3xl space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-stone-900">Manager Calibration</span>
              <Bot className="w-4 h-4 text-amber-700" />
            </div>

            <p className="text-[11px] text-stone-500">
              Approve or correct AI judgments to train Whisper vocabulary and prompt examples.
            </p>

            <div className="flex items-center gap-2 pt-1">
              <button
                onClick={() => handleCorrection('overall_analysis', 'approved')}
                className="flex-1 flex items-center justify-center gap-1.5 py-2.5 rounded-full bg-emerald-100 hover:bg-emerald-200 text-emerald-950 border border-emerald-300 text-xs font-bold transition-all apple-btn-active shadow-2xs"
              >
                <ThumbsUp className="w-3.5 h-3.5" />
                <span>Approve Analysis</span>
              </button>
              <button
                onClick={() => {
                  const correction = prompt('Enter corrected intent or transcription word:');
                  if (correction) handleCorrection('transcription', correction);
                }}
                className="flex-1 flex items-center justify-center gap-1.5 py-2.5 rounded-full bg-orange-100 hover:bg-orange-200 text-orange-950 border border-orange-300 text-xs font-bold transition-all apple-btn-active shadow-2xs"
              >
                <ThumbsDown className="w-3.5 h-3.5" />
                <span>Correct & Train</span>
              </button>
            </div>

            {feedbackSent && (
              <p className="text-[11px] text-emerald-800 text-center font-bold animate-apple-in">
                ✓ Saved to self-learning flywheel!
              </p>
            )}
          </div>

        </div>

      </div>

    </div>
  );
};
