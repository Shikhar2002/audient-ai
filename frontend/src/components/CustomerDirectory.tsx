import React, { useState, useEffect } from 'react';
import { CustomerSummary, CustomerFrequencyItem } from '../types';
import { getCustomerFrequencyRadar } from '../api';
import {
  Search, ChevronRight, AlertTriangle, CheckCircle2,
  Clock, Flame, ShieldAlert, PhoneCall, Filter
} from 'lucide-react';

interface CustomerDirectoryProps {
  customers: CustomerSummary[];
  onSelectCustomer: (customerId: string) => void;
  onSelectCall?: (callId: string) => void;
  loading: boolean;
}

export const CustomerDirectory: React.FC<CustomerDirectoryProps> = ({
  onSelectCustomer,
  onSelectCall,
}) => {
  const [selectedWindow, setSelectedWindow] = useState<string>('all');
  const [frequencyData, setFrequencyData] = useState<CustomerFrequencyItem[]>([]);
  const [loadingRadar, setLoadingRadar] = useState<boolean>(true);
  const [search, setSearch] = useState('');
  const [frustrationFilter, setFrustrationFilter] = useState<string>('all');

  useEffect(() => {
    loadRadarData(selectedWindow);
  }, [selectedWindow]);

  const loadRadarData = async (window: string) => {
    setLoadingRadar(true);
    try {
      const data = await getCustomerFrequencyRadar(window);
      setFrequencyData(data);
    } catch (e) {
      console.error('Failed to load frequency radar', e);
    } finally {
      setLoadingRadar(false);
    }
  };

  const timeWindows = [
    { id: 'all', label: 'All History', icon: '🌐' },
    { id: '30m', label: 'Last 30 Min', icon: '⚡' },
    { id: '60m', label: 'Last 60 Min', icon: '⏱️' },
    { id: '3h', label: 'Last 3 Hours', icon: '🕒' },
    { id: '6h', label: 'Last 6 Hours', icon: '🕕' },
    { id: '24h', label: 'Today (24h)', icon: '📅' },
    { id: '7d', label: 'This Week (7d)', icon: '🗓️' },
  ];

  const filtered = frequencyData.filter(c => {
    const nameMatch = c.customer_name.toLowerCase().includes(search.toLowerCase()) ||
                      c.customer_id.toLowerCase().includes(search.toLowerCase()) ||
                      c.topics.some(t => t.toLowerCase().includes(search.toLowerCase()));
    const frustMatch = frustrationFilter === 'all' || c.frustration_status === frustrationFilter;
    return nameMatch && frustMatch;
  });

  const criticalCount = frequencyData.filter(c => c.urgency === 'critical').length;
  const repeatCallersCount = frequencyData.filter(c => c.window_count >= 2).length;
  const escalatingCount = frequencyData.filter(c => c.frustration_status === 'escalating' || c.frustration_status === 'frustrated').length;

  return (
    <div className="space-y-6 animate-apple-in">
      
      {/* Top Banner */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-sm font-bold text-stone-900 tracking-tight">Customer Repeat Frequency & Frustration Radar</h2>
            <span className="text-[9px] font-extrabold tracking-widest uppercase px-2 py-0.5 rounded-full bg-orange-100 text-orange-950 border border-orange-300">
              Churn & Repeat Caller Radar
            </span>
          </div>
          <p className="text-xs text-stone-500">
            Real-time repeat caller frequency velocity (30m to 7d), topic tracking, customer sentiment trajectory, and unresolved frustration signals
          </p>
        </div>

        {/* Search */}
        <div className="flex items-center gap-2 px-3.5 py-1.5 rounded-xl bg-[#faf8f4] border border-[rgba(120,110,95,0.2)] text-xs text-stone-700 w-72 shadow-2xs">
          <Search className="w-3.5 h-3.5 text-stone-400" />
          <input
            type="text"
            placeholder="Search customer, topic, or ID..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="bg-transparent text-xs text-stone-900 placeholder-stone-400 focus:outline-none w-full"
          />
        </div>
      </div>

      {/* Top Summary Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        
        <div className="apple-glass-card p-5 rounded-3xl border-orange-200/80 bg-orange-50/70">
          <div className="flex items-center justify-between text-orange-800 mb-1">
            <span className="text-[11px] font-bold uppercase tracking-wider">Critical Callback Urgency</span>
            <ShieldAlert className="w-4 h-4 text-orange-700" />
          </div>
          <div className="flex items-baseline gap-2 pt-1">
            <span className="text-3xl font-bold text-orange-950 tabular-nums">{criticalCount}</span>
            <span className="text-xs text-orange-800 font-medium">customers need manager review</span>
          </div>
        </div>

        <div className="apple-glass-card p-5 rounded-3xl border-amber-200/80 bg-amber-50/70">
          <div className="flex items-center justify-between text-amber-800 mb-1">
            <span className="text-[11px] font-bold uppercase tracking-wider">Rapid Repeat Callers</span>
            <PhoneCall className="w-4 h-4 text-amber-700" />
          </div>
          <div className="flex items-baseline gap-2 pt-1">
            <span className="text-3xl font-bold text-amber-950 tabular-nums">{repeatCallersCount}</span>
            <span className="text-xs text-amber-800 font-medium">called ≥ 2 times in window</span>
          </div>
        </div>

        <div className="apple-glass-card p-5 rounded-3xl border-rose-200/80 bg-rose-50/70">
          <div className="flex items-center justify-between text-rose-800 mb-1">
            <span className="text-[11px] font-bold uppercase tracking-wider">Frustration Trajectory</span>
            <Flame className="w-4 h-4 text-rose-700" />
          </div>
          <div className="flex items-baseline gap-2 pt-1">
            <span className="text-3xl font-bold text-rose-950 tabular-nums">{escalatingCount}</span>
            <span className="text-xs text-rose-800 font-medium">customers experiencing friction</span>
          </div>
        </div>

      </div>

      {/* Rolling Time Window Filter Navigation */}
      <div className="apple-glass p-3 rounded-2xl flex flex-wrap items-center justify-between gap-3 shadow-xs">
        
        <div className="flex items-center gap-1.5 overflow-x-auto py-1">
          <span className="text-xs text-stone-500 font-bold mr-1 flex items-center gap-1">
            <Clock className="w-3.5 h-3.5" /> Time Window:
          </span>
          {timeWindows.map((tw) => {
            const isActive = selectedWindow === tw.id;
            return (
              <button
                key={tw.id}
                onClick={() => setSelectedWindow(tw.id)}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold transition-all apple-btn-active ${
                  isActive
                    ? 'bg-stone-900 text-white font-bold shadow-xs'
                    : 'bg-[#eae5db] text-stone-700 hover:text-stone-900 hover:bg-[#ded8cb]'
                }`}
              >
                <span>{tw.icon}</span>
                <span>{tw.label}</span>
              </button>
            );
          })}
        </div>

        {/* Frustration Level Filter */}
        <div className="flex items-center gap-2 text-xs text-stone-600">
          <Filter className="w-3.5 h-3.5 text-stone-500" />
          <span>Frustration:</span>
          <select
            value={frustrationFilter}
            onChange={(e) => setFrustrationFilter(e.target.value)}
            className="bg-[#faf8f4] border border-[rgba(120,110,95,0.2)] rounded-xl px-2.5 py-1 text-xs text-stone-900 focus:outline-none shadow-2xs"
          >
            <option value="all">All Sentiment</option>
            <option value="escalating">🔥 Escalating Frustration</option>
            <option value="frustrated">⚠️ Distressed / Unresolved</option>
            <option value="satisfied">🟢 Satisfied</option>
            <option value="stable">🟡 Stable</option>
          </select>
        </div>

      </div>

      {/* Main Repeat Frequency Radar Table */}
      <div className="apple-glass rounded-3xl overflow-hidden shadow-xs">
        <div className="px-6 py-4 border-b border-[rgba(120,110,95,0.12)] flex items-center justify-between bg-[#faf8f4]/95">
          <div>
            <h3 className="text-xs font-bold text-stone-900 uppercase tracking-wider">
              Repeat Contact Queue • Window: {timeWindows.find(w => w.id === selectedWindow)?.label}
            </h3>
            <p className="text-[11px] text-stone-500">Sorted by urgency, repeat frequency velocity, and escalation risk</p>
          </div>
          <span className="text-[11px] text-stone-700 font-bold tabular-nums bg-[#eae5db] px-2.5 py-1 rounded-full border border-[rgba(120,110,95,0.15)]">
            Showing {filtered.length} customers
          </span>
        </div>

        {loadingRadar ? (
          <div className="py-24 text-center text-stone-400 text-sm animate-pulse">
            Analyzing customer contact frequencies and frustration trajectories...
          </div>
        ) : filtered.length === 0 ? (
          <div className="py-20 text-center space-y-3">
            <p className="text-stone-500 text-sm">No customers recorded calls in the selected timeframe ({timeWindows.find(w => w.id === selectedWindow)?.label}).</p>
            <button
              onClick={() => setSelectedWindow('all')}
              className="text-xs text-emerald-900 font-bold hover:underline"
            >
              Switch to "All History"
            </button>
          </div>
        ) : (
          <div className="divide-y divide-[rgba(120,110,95,0.08)] overflow-x-auto bg-[#faf8f4]">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#f2eee5] text-stone-600 uppercase text-[10px] tracking-wider font-semibold">
                <tr>
                  <th className="py-3.5 px-6">Customer Profile</th>
                  <th className="py-3.5 px-6">Calls in Window</th>
                  <th className="py-3.5 px-6">Topic(s) Discussed</th>
                  <th className="py-3.5 px-6">Frustration Status</th>
                  <th className="py-3.5 px-6">Latest Interaction Diagnosis</th>
                  <th className="py-3.5 px-6">Resolution</th>
                  <th className="py-3.5 px-6 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[rgba(120,110,95,0.08)]">
                {filtered.map((c) => {
                  const isCritical = c.urgency === 'critical';

                  return (
                    <tr
                      key={c.customer_id}
                      className="hover:bg-[#f2eee5]/80 transition-colors group"
                    >
                      {/* Customer Profile */}
                      <td className="py-4 px-6">
                        <div className="flex items-center gap-2.5">
                          <div className={`w-8 h-8 rounded-xl flex items-center justify-center font-bold text-xs border ${
                            isCritical
                              ? 'bg-orange-100 text-orange-950 border-orange-300 shadow-2xs'
                              : 'bg-emerald-100 text-emerald-950 border-emerald-300'
                          }`}>
                            {c.customer_name.charAt(0)}
                          </div>
                          <div>
                            <p className="font-bold text-stone-900 text-xs">{c.customer_name}</p>
                            <p className="text-[10px] text-stone-400 font-mono">{c.customer_id}</p>
                          </div>
                        </div>
                      </td>

                      {/* Frequency in Selected Window */}
                      <td className="py-4 px-6">
                        <div className="space-y-1">
                          <span className={`inline-flex items-center gap-1 font-extrabold px-2.5 py-0.5 rounded-lg text-xs tabular-nums border ${
                            c.window_count >= 3
                              ? 'bg-orange-600 text-white border-orange-700 shadow-2xs'
                              : c.window_count >= 2
                              ? 'bg-orange-100 text-orange-950 border-orange-300'
                              : 'bg-stone-100 text-stone-700 border-stone-200'
                          }`}>
                            {c.window_count} {c.window_count === 1 ? 'call' : 'calls'}
                          </span>
                          <p className="text-[10px] text-stone-500 font-mono">
                            {c.total_calls} total history
                          </p>
                        </div>
                      </td>

                      {/* Topics */}
                      <td className="py-4 px-6">
                        <div className="flex flex-wrap gap-1 max-w-xs">
                          {c.topics.map((t, idx) => (
                            <span
                              key={idx}
                              className="text-[10px] font-semibold bg-[#eae5db] text-stone-800 px-2 py-0.5 rounded-md border border-[rgba(120,110,95,0.15)]"
                            >
                              {t}
                            </span>
                          ))}
                        </div>
                      </td>

                      {/* Frustration Trajectory */}
                      <td className="py-4 px-6">
                        <div className="space-y-0.5">
                          <span className={`inline-flex items-center px-2 py-0.5 rounded text-[11px] font-bold border ${
                            c.frustration_status === 'escalating'
                              ? 'bg-rose-100 text-rose-950 border-rose-300'
                              : c.frustration_status === 'frustrated'
                              ? 'bg-orange-100 text-orange-950 border-orange-300'
                              : c.frustration_status === 'satisfied'
                              ? 'bg-emerald-100 text-emerald-950 border-emerald-300'
                              : 'bg-stone-100 text-stone-800 border-stone-200'
                          }`}>
                            {c.frustration_label}
                          </span>
                          <p className="text-[10px] text-stone-500 font-medium">
                            Latest Mood: <strong className="text-stone-700">{c.latest_mood > 0 ? `+${c.latest_mood}` : c.latest_mood} / 2</strong>
                          </p>
                        </div>
                      </td>

                      {/* Latest Summary & Experience Diagnosis */}
                      <td className="py-4 px-6 max-w-xs">
                        <p className="text-xs text-stone-800 font-serif italic truncate" title={c.latest_summary}>
                          "{c.latest_summary}"
                        </p>
                        <p className="text-[10px] text-stone-500 mt-0.5">
                          Latest Topic: <strong className="text-stone-700">{c.latest_topic}</strong>
                        </p>
                      </td>

                      {/* Resolution */}
                      <td className="py-4 px-6">
                        {c.latest_resolved ? (
                          <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-900 bg-emerald-100 px-2.5 py-0.5 rounded-full border border-emerald-300">
                            <CheckCircle2 className="w-3 h-3 text-emerald-700" /> Resolved
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-[11px] font-bold text-orange-950 bg-orange-100 px-2.5 py-0.5 rounded-full border border-orange-300">
                            <AlertTriangle className="w-3 h-3 text-orange-700" /> Pending Fix
                          </span>
                        )}
                      </td>

                      {/* Actions */}
                      <td className="py-4 px-6 text-right">
                        <div className="flex items-center justify-end gap-2">
                          {onSelectCall && (
                            <button
                              onClick={() => onSelectCall(c.latest_call_id)}
                              className="px-2.5 py-1 rounded-xl bg-stone-900 hover:bg-stone-800 text-white text-[11px] font-bold apple-btn-active shadow-2xs transition-all"
                              title="Listen to latest recording"
                            >
                              Listen Call
                            </button>
                          )}
                          <button
                            onClick={() => onSelectCustomer(c.customer_id)}
                            className="p-1.5 rounded-xl bg-[#eae5db] hover:bg-[#ded8cb] text-stone-700 hover:text-stone-900 border border-[rgba(120,110,95,0.15)] apple-btn-active transition-all"
                            title="View complete customer call history timeline"
                          >
                            <ChevronRight className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

    </div>
  );
};
