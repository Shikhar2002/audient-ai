import React, { useState } from 'react';
import { AttentionQueueItem } from '../types';
import {
  AlertTriangle, CheckCircle2,
  Sparkles, ChevronRight, HelpCircle,
  Flame, CheckCircle, Headphones, ArrowRight
} from 'lucide-react';
import axios from 'axios';

interface AttentionQueueProps {
  queue: AttentionQueueItem[];
  onSelectCall: (callId: string) => void;
  loading: boolean;
  onRefresh?: () => void;
}

export const AttentionQueue: React.FC<AttentionQueueProps> = ({
  queue,
  onSelectCall,
  loading,
  onRefresh,
}) => {
  const [activeViewTab, setActiveViewTab] = useState<'urgent' | 'resolved' | 'all'>('urgent');
  const [categoryFilter, setCategoryFilter] = useState<string>('all');
  const [showGuide, setShowGuide] = useState<boolean>(true);
  const [seeding, setSeeding] = useState(false);

  const urgentCalls = queue.filter(q => q.attention_score >= 60 || !q.resolved);
  const resolvedCalls = queue.filter(q => q.resolved && q.attention_score < 60);

  const currentList = activeViewTab === 'urgent' 
    ? urgentCalls 
    : activeViewTab === 'resolved' 
    ? resolvedCalls 
    : queue;

  const filteredQueue = currentList.filter(item => {
    return categoryFilter === 'all' || item.issue_category === categoryFilter;
  });

  const topUrgentCall = queue.length > 0 ? [...queue].sort((a, b) => b.attention_score - a.attention_score)[0] : null;

  const handleSeedDemo = async () => {
    setSeeding(true);
    try {
      await axios.post('/api/system/seed-demo');
      if (onRefresh) onRefresh();
    } catch (e) {
      console.error('Seed demo error', e);
    } finally {
      setSeeding(false);
    }
  };

  return (
    <div className="space-y-6 animate-apple-in">
      
      {/* 1. Manager Morning Briefing Hero Banner */}
      {queue.length > 0 && topUrgentCall && (
        <div className="apple-glass p-6 rounded-3xl border-l-4 border-l-orange-600 space-y-4 shadow-sm">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="space-y-1 max-w-2xl">
              <div className="flex items-center gap-2">
                <span className="text-[10px] font-extrabold uppercase tracking-widest px-2.5 py-0.5 rounded-full bg-orange-100 text-orange-950 border border-orange-300">
                  Priority Action
                </span>
                <span className="text-xs text-stone-500 font-medium">Daily Quality Radar Briefing</span>
              </div>
              <h2 className="text-lg font-bold text-stone-900 tracking-tight">
                {urgentCalls.length} calls need your review today
              </h2>
              <p className="text-xs text-stone-600 leading-relaxed">
                Top escalation: <strong className="text-stone-900">{topUrgentCall.customer_name}</strong> experienced a {topUrgentCall.primary_reason.toLowerCase()}. The representative was unable to resolve the issue on the call.
              </p>
            </div>

            <button
              onClick={() => onSelectCall(topUrgentCall.call_id)}
              className="flex items-center gap-2 px-5 py-2.5 rounded-full bg-stone-900 hover:bg-stone-800 text-white font-bold text-xs shadow-sm apple-btn-active transition-all"
            >
              <span>Review Top Call ({topUrgentCall.attention_score}/100)</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}

      {/* 2. Simple 3-Step "How This Works" Explainer (Dismissable) */}
      {showGuide && (
        <div className="apple-glass p-5 rounded-3xl bg-[#eeeae0]/80 space-y-3 relative">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <HelpCircle className="w-4 h-4 text-emerald-800" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-stone-900">How Call-Centre Radar Works in 3 Steps</h3>
            </div>
            <button
              onClick={() => setShowGuide(false)}
              className="text-xs text-stone-500 hover:text-stone-900 font-medium"
            >
              Hide Guide ✕
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs pt-1">
            <div className="p-3 rounded-2xl bg-[#faf8f4] border border-[rgba(120,110,95,0.15)] space-y-1">
              <p className="font-bold text-stone-900">1. Automatic Listening & Transcription</p>
              <p className="text-stone-600 text-[11px] leading-relaxed">
                Raw telephone recordings are separated into agent (left) and customer (right) channels with exact word timestamps.
              </p>
            </div>

            <div className="p-3 rounded-2xl bg-[#faf8f4] border border-[rgba(120,110,95,0.15)] space-y-1">
              <p className="font-bold text-stone-900">2. Smart Priority Scoring</p>
              <p className="text-stone-600 text-[11px] leading-relaxed">
                AI scores each call from 0 to 100 based on unresolved complaints, customer anger, and representative stress.
              </p>
            </div>

            <div className="p-3 rounded-2xl bg-[#faf8f4] border border-[rgba(120,110,95,0.15)] space-y-1">
              <p className="font-bold text-stone-900">3. Clickable Proof & Audio Sync</p>
              <p className="text-stone-600 text-[11px] leading-relaxed">
                Every AI summary links to exact spoken quotes. Click any citation to jump the audio player right to that second.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* 3. Simple View Filter Tabs */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[rgba(120,110,95,0.15)] pb-3">
        <div className="flex items-center gap-2">
          <button
            onClick={() => setActiveViewTab('urgent')}
            className={`flex items-center gap-1.5 px-4 py-2 rounded-full text-xs font-bold transition-all apple-btn-active ${
              activeViewTab === 'urgent'
                ? 'bg-orange-100 text-orange-950 border border-orange-300 shadow-2xs'
                : 'text-stone-600 hover:text-stone-900 hover:bg-[#eae5db]'
            }`}
          >
            <Flame className="w-3.5 h-3.5 text-orange-700" />
            <span>Needs Review ({urgentCalls.length})</span>
          </button>

          <button
            onClick={() => setActiveViewTab('resolved')}
            className={`flex items-center gap-1.5 px-4 py-2 rounded-full text-xs font-bold transition-all apple-btn-active ${
              activeViewTab === 'resolved'
                ? 'bg-emerald-100 text-emerald-950 border border-emerald-300 shadow-2xs'
                : 'text-stone-600 hover:text-stone-900 hover:bg-[#eae5db]'
            }`}
          >
            <CheckCircle className="w-3.5 h-3.5 text-emerald-700" />
            <span>Resolved ({resolvedCalls.length})</span>
          </button>

          <button
            onClick={() => setActiveViewTab('all')}
            className={`px-3.5 py-2 rounded-full text-xs font-semibold transition-all apple-btn-active ${
              activeViewTab === 'all'
                ? 'bg-stone-900 text-white shadow-2xs'
                : 'text-stone-600 hover:text-stone-900 hover:bg-[#eae5db]'
            }`}
          >
            <span>All Calls ({queue.length})</span>
          </button>
        </div>

        {/* Category Dropdown */}
        <div className="flex items-center gap-2 text-xs text-stone-600">
          <span>Filter by Topic:</span>
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="bg-[#faf8f4] border border-[rgba(120,110,95,0.2)] rounded-xl px-3 py-1.5 text-xs text-stone-900 focus:outline-none focus:border-emerald-800 shadow-2xs"
          >
            <option value="all">All Topics</option>
            <option value="billing_dispute">Billing Dispute</option>
            <option value="card_fraud_block">Card Fraud / Block</option>
            <option value="loan_query">Loan Query</option>
            <option value="account_access">Account Access</option>
            <option value="complaint_escalation">Complaint Escalation</option>
            <option value="other">Other</option>
          </select>
        </div>
      </div>

      {/* 4. Empty State Banner */}
      {queue.length === 0 && !loading && (
        <div className="apple-glass p-12 rounded-3xl text-center space-y-4 border-dashed border-[rgba(120,110,95,0.3)]">
          <div className="w-14 h-14 rounded-2xl bg-amber-100/70 border border-amber-300/60 flex items-center justify-center mx-auto shadow-sm">
            <Sparkles className="w-7 h-7 text-amber-700" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-stone-900 tracking-tight">Ready to Analyze Calls</h3>
            <p className="text-xs text-stone-600 max-w-md mx-auto mt-1 leading-relaxed">
              No calls have been processed yet. Click below to load our calibrated demo dataset or drop your recording into the Judge Sandbox.
            </p>
          </div>
          <button
            onClick={handleSeedDemo}
            disabled={seeding}
            className="px-5 py-2.5 rounded-full bg-gradient-to-r from-emerald-800 to-emerald-900 hover:from-emerald-700 text-white font-bold text-xs shadow-md shadow-emerald-950/20 apple-btn-active transition-all"
          >
            {seeding ? 'Loading Demo Calls...' : '⚡ Load Calibrated Demo Calls (10 Sample Calls)'}
          </button>
        </div>
      )}

      {/* 5. Simplified & Human-Friendly Call Cards */}
      {queue.length > 0 && (
        <div className="space-y-3">
          {filteredQueue.map((item) => {
            const isHighRisk = item.attention_score >= 70;
            const isMediumRisk = item.attention_score >= 40 && item.attention_score < 70;

            return (
              <div
                key={item.call_id}
                onClick={() => onSelectCall(item.call_id)}
                className="apple-glass p-5 rounded-2xl hover:border-emerald-800/40 cursor-pointer transition-all space-y-3 group shadow-2xs select-none"
              >
                {/* Top Row: Customer Name, Risk Badge, Resolution Pill */}
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-3">
                    <div className="w-9 h-9 rounded-full bg-[#eae5db] border border-[rgba(120,110,95,0.2)] flex items-center justify-center font-bold text-stone-800 text-xs">
                      {item.customer_name.charAt(0)}
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <h4 className="text-sm font-bold text-stone-900 group-hover:text-emerald-900 transition-colors">
                          {item.customer_name}
                        </h4>
                        <span className="text-[10px] text-stone-400 font-mono">({item.call_id})</span>
                      </div>
                      <p className="text-xs text-stone-500">
                        Representative: <span className="text-stone-800 font-medium">{item.agent_name}</span>
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    {/* Resolution Status */}
                    {item.resolved ? (
                      <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-900 bg-emerald-100/90 px-3 py-1 rounded-full border border-emerald-300">
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-700" /> Resolved
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-[11px] font-bold text-orange-950 bg-orange-100/90 px-3 py-1 rounded-full border border-orange-300">
                        <AlertTriangle className="w-3.5 h-3.5 text-orange-700" /> Escalated
                      </span>
                    )}

                    {/* Attention Score Badge */}
                    <div className="text-right">
                      <span
                        className={`inline-flex items-center justify-center font-extrabold px-3 py-1 rounded-xl text-xs tabular-nums border ${
                          isHighRisk
                            ? 'bg-orange-600 text-white border-orange-700 shadow-2xs'
                            : isMediumRisk
                            ? 'bg-amber-100 text-amber-950 border-amber-300'
                            : 'bg-emerald-100 text-emerald-950 border-emerald-300'
                        }`}
                      >
                        Risk {item.attention_score}/100
                      </span>
                    </div>
                  </div>
                </div>

                {/* Middle Row: Why Attention is Needed & Summary */}
                <div className="bg-[#f4f1ea] p-3 rounded-xl border border-[rgba(120,110,95,0.1)] space-y-1">
                  <div className="flex items-center gap-2 text-xs">
                    <span className="font-bold text-stone-900">Why attention is needed:</span>
                    <span className="text-orange-950 font-semibold">{item.primary_reason}</span>
                    <span className="text-stone-400">•</span>
                    <span className="text-stone-500 uppercase font-semibold text-[10px]">{item.issue_category.replace(/_/g, ' ')}</span>
                  </div>
                  <p className="text-xs text-stone-700 font-serif italic">
                    "{item.summary || 'Summary generated by speech pipeline...'}"
                  </p>
                </div>

                {/* Bottom Row: Quick Action Link */}
                <div className="flex items-center justify-between text-xs pt-1">
                  <span className="text-stone-500 text-[11px] flex items-center gap-1">
                    <Headphones className="w-3.5 h-3.5" /> Click anywhere to listen & inspect proof
                  </span>
                  <div className="inline-flex items-center gap-1 text-stone-800 group-hover:text-emerald-900 font-bold group-hover:translate-x-0.5 transition-all text-xs">
                    <span>Inspect Recording</span>
                    <ChevronRight className="w-4 h-4" />
                  </div>
                </div>

              </div>
            );
          })}
        </div>
      )}

    </div>
  );
};
