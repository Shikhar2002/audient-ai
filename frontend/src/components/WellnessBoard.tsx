import React, { useState } from 'react';
import { AgentBurnout } from '../types';
import { HeartPulse, ShieldAlert, Coffee, CheckCircle2 } from 'lucide-react';

interface WellnessBoardProps {
  agents: AgentBurnout[];
  loading?: boolean;
}

export const WellnessBoard: React.FC<WellnessBoardProps> = ({
  agents,
}) => {
  const [suggestedBreak, setSuggestedBreak] = useState<Record<string, boolean>>({});

  const handleSuggestBreak = (agentId: string) => {
    setSuggestedBreak(prev => ({ ...prev, [agentId]: true }));
  };

  const criticalAgents = agents.filter(a => a.risk_level === 'critical');
  const watchAgents = agents.filter(a => a.risk_level === 'watch');

  return (
    <div className="space-y-6 animate-apple-in">
      
      {/* Header */}
      <div>
        <div className="flex items-center gap-2">
          <h2 className="text-sm font-bold text-stone-900 tracking-tight">Representative Wellness & Fatigue Radar</h2>
          <span className="text-[9px] font-bold tracking-widest uppercase px-2 py-0.5 rounded-full bg-orange-100 text-orange-900 border border-orange-300">
            Fatigue Prevention
          </span>
        </div>
        <p className="text-xs text-stone-500">
          Proactive agent fatigue detection tracking consecutive high-stress escalations to prevent representative burnout
        </p>
      </div>

      {/* Wellness Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="apple-glass-card p-5 rounded-3xl border-orange-200/80 bg-orange-50/70">
          <div className="flex items-center justify-between text-orange-800 mb-1.5">
            <span className="text-[11px] font-bold uppercase tracking-wider">Critical Fatigue (≥5 Calls)</span>
            <ShieldAlert className="w-4 h-4 text-orange-700" />
          </div>
          <p className="text-2xl font-bold text-orange-950 tabular-nums">{criticalAgents.length} Representatives</p>
          <p className="text-[11px] text-orange-800/80 mt-0.5">Immediate break recommendation triggered</p>
        </div>

        <div className="apple-glass-card p-5 rounded-3xl border-amber-200/80 bg-amber-50/70">
          <div className="flex items-center justify-between text-amber-800 mb-1.5">
            <span className="text-[11px] font-bold uppercase tracking-wider">Watch List (3-4 Calls)</span>
            <HeartPulse className="w-4 h-4 text-amber-700" />
          </div>
          <p className="text-2xl font-bold text-amber-950 tabular-nums">{watchAgents.length} Representatives</p>
          <p className="text-[11px] text-amber-800/80 mt-0.5">Monitor next queue assignment</p>
        </div>

        <div className="apple-glass-card p-5 rounded-3xl border-emerald-200/70 bg-emerald-50/70">
          <div className="flex items-center justify-between text-emerald-800 mb-1.5">
            <span className="text-[11px] font-bold uppercase tracking-wider">Normal Health</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-700" />
          </div>
          <p className="text-2xl font-bold text-emerald-950 tabular-nums">
            {agents.filter(a => a.risk_level === 'normal').length} Representatives
          </p>
          <p className="text-[11px] text-emerald-800/80 mt-0.5">Balanced workload distribution</p>
        </div>
      </div>

      {/* Wellness Table */}
      <div className="apple-glass rounded-3xl overflow-hidden shadow-xs">
        <div className="px-6 py-4 border-b border-[rgba(120,110,95,0.12)] flex items-center justify-between bg-[#faf8f4]/95">
          <h3 className="text-xs font-bold text-stone-900 uppercase tracking-wider">Representative Fatigue Status</h3>
          <span className="text-xs text-stone-500 font-medium">{agents.length} Representatives Monitored</span>
        </div>

        {agents.length === 0 ? (
          <div className="py-16 text-center text-xs text-stone-400">
            No agent wellness records found.
          </div>
        ) : (
          <div className="divide-y divide-[rgba(120,110,95,0.08)] overflow-x-auto bg-[#faf8f4]">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#f2eee5] text-stone-600 uppercase text-[10px] tracking-wider font-semibold">
                <tr>
                  <th className="py-3.5 px-6">Representative</th>
                  <th className="py-3.5 px-6">Consecutive Escalations</th>
                  <th className="py-3.5 px-6">Recent Scores</th>
                  <th className="py-3.5 px-6">Agent Mood Trend</th>
                  <th className="py-3.5 px-6">Fatigue Level</th>
                  <th className="py-3.5 px-6 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[rgba(120,110,95,0.08)]">
                {agents.map((agent) => {
                  const isBreakGiven = suggestedBreak[agent.agent_id];
                  return (
                    <tr key={agent.agent_id} className="hover:bg-[#f2eee5]/80 transition-colors">
                      
                      {/* Name */}
                      <td className="py-4 px-6 font-semibold text-stone-900">
                        <div className="flex items-center gap-2.5">
                          <div className="w-7 h-7 rounded-xl bg-emerald-100 text-emerald-900 border border-emerald-200 flex items-center justify-center font-bold text-xs">
                            {agent.agent_name.charAt(0)}
                          </div>
                          <div>
                            <p className="text-xs font-bold text-stone-900">{agent.agent_name}</p>
                            <p className="text-[10px] text-stone-400 font-mono">{agent.agent_id}</p>
                          </div>
                        </div>
                      </td>

                      {/* Consecutive Count */}
                      <td className="py-4 px-6">
                        <span className={`text-xs font-bold tabular-nums ${
                          agent.consecutive_high_risk >= 5
                            ? 'text-orange-900'
                            : agent.consecutive_high_risk >= 3
                            ? 'text-amber-900'
                            : 'text-stone-600'
                        }`}>
                          {agent.consecutive_high_risk} in a row
                        </span>
                      </td>

                      {/* Recent Scores */}
                      <td className="py-4 px-6">
                        <div className="flex items-center gap-1">
                          {agent.recent_scores && agent.recent_scores.length > 0 ? (
                            agent.recent_scores.slice(0, 5).map((score, i) => (
                              <span
                                key={i}
                                className={`text-[10px] font-bold px-1.5 py-0.5 rounded-md tabular-nums ${
                                  score >= 70
                                    ? 'bg-orange-100 text-orange-900 border border-orange-300'
                                    : score >= 40
                                    ? 'bg-amber-100 text-amber-900 border border-amber-300'
                                    : 'bg-emerald-100 text-emerald-900 border border-emerald-300'
                                }`}
                              >
                                {score}
                              </span>
                            ))
                          ) : (
                            <span className="text-stone-400 text-xs">—</span>
                          )}
                        </div>
                      </td>

                      {/* Mood Trend */}
                      <td className="py-4 px-6 font-semibold tabular-nums text-xs">
                        {agent.agent_mood_trend >= 0.5 ? (
                          <span className="text-emerald-800">Positive (+{agent.agent_mood_trend})</span>
                        ) : agent.agent_mood_trend <= -0.5 ? (
                          <span className="text-orange-800">Fatigued ({agent.agent_mood_trend})</span>
                        ) : (
                          <span className="text-stone-500">Neutral ({agent.agent_mood_trend})</span>
                        )}
                      </td>

                      {/* Fatigue Level */}
                      <td className="py-4 px-6">
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                          agent.risk_level === 'critical'
                            ? 'bg-orange-100 text-orange-900 border border-orange-300'
                            : agent.risk_level === 'watch'
                            ? 'bg-amber-100 text-amber-900 border border-amber-300'
                            : 'bg-emerald-100 text-emerald-900 border border-emerald-300'
                        }`}>
                          {agent.risk_level}
                        </span>
                      </td>

                      {/* Action */}
                      <td className="py-4 px-6 text-right">
                        {isBreakGiven ? (
                          <span className="inline-flex items-center gap-1 text-emerald-800 text-xs font-semibold">
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-700" /> Break Scheduled
                          </span>
                        ) : agent.risk_level !== 'normal' ? (
                          <button
                            onClick={() => handleSuggestBreak(agent.agent_id)}
                            className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-orange-100 hover:bg-orange-200 text-orange-950 border border-orange-300/80 font-bold text-xs transition-all apple-btn-active shadow-2xs"
                          >
                            <Coffee className="w-3.5 h-3.5" />
                            <span>Assign Rest</span>
                          </button>
                        ) : (
                          <span className="text-xs text-stone-400 font-medium">Optimal</span>
                        )}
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
