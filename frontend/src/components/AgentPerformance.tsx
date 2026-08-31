import React from 'react';
import { AgentStats } from '../types';
import { UserCheck } from 'lucide-react';

interface AgentPerformanceProps {
  agents: AgentStats[];
  loading?: boolean;
}

export const AgentPerformance: React.FC<AgentPerformanceProps> = ({
  agents,
}) => {
  const formatDuration = (ms: number) => {
    const totalSecs = Math.round(ms / 1000);
    const mins = Math.floor(totalSecs / 60);
    const secs = totalSecs % 60;
    return `${mins}m ${secs}s`;
  };

  return (
    <div className="space-y-6 animate-apple-in">
      
      {/* Header */}
      <div>
        <h2 className="text-sm font-bold text-stone-900 tracking-tight flex items-center gap-2">
          <span>Representative QA & Performance</span>
          <UserCheck className="w-4 h-4 text-emerald-800" />
        </h2>
        <p className="text-xs text-stone-500">Call handling metrics, resolution rates, repeat question frequencies, and average quality scores</p>
      </div>

      {/* Agents Table */}
      <div className="apple-glass rounded-3xl overflow-hidden shadow-xs">
        {agents.length === 0 ? (
          <div className="py-16 text-center text-xs text-stone-400">
            No agent data available.
          </div>
        ) : (
          <div className="divide-y divide-[rgba(120,110,95,0.08)] overflow-x-auto bg-[#faf8f4]">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#f2eee5] text-stone-600 uppercase text-[10px] tracking-wider font-semibold">
                <tr>
                  <th className="py-3.5 px-6">Representative</th>
                  <th className="py-3.5 px-6">Calls Handled</th>
                  <th className="py-3.5 px-6">Avg Duration</th>
                  <th className="py-3.5 px-6">Resolution Rate</th>
                  <th className="py-3.5 px-6">Repeats / Call</th>
                  <th className="py-3.5 px-6">Avg Risk Score</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[rgba(120,110,95,0.08)]">
                {agents.map((agent) => (
                  <tr key={agent.agent_id} className="hover:bg-[#f2eee5]/80 transition-colors">
                    
                    {/* Representative Name */}
                    <td className="py-4 px-6 font-semibold text-stone-900">
                      <div className="flex items-center gap-2.5">
                        <div className="w-7 h-7 rounded-xl bg-emerald-100 text-emerald-950 border border-emerald-300 flex items-center justify-center font-bold text-xs">
                          {agent.agent_name.charAt(0)}
                        </div>
                        <div>
                          <p className="text-xs text-stone-900 font-bold">{agent.agent_name}</p>
                          <p className="text-[10px] text-stone-400 font-mono">{agent.agent_id}</p>
                        </div>
                      </div>
                    </td>

                    {/* Total Calls */}
                    <td className="py-4 px-6 text-stone-700 tabular-nums">
                      {agent.total_calls} calls
                    </td>

                    {/* Handle Time */}
                    <td className="py-4 px-6 text-stone-700 tabular-nums">
                      {formatDuration(agent.avg_handle_time_ms)}
                    </td>

                    {/* Resolution Rate */}
                    <td className="py-4 px-6">
                      <span className={`font-bold tabular-nums ${
                        agent.resolution_rate >= 0.8 ? 'text-emerald-800' : 'text-amber-800'
                      }`}>
                        {Math.round(agent.resolution_rate * 100)}%
                      </span>
                    </td>

                    {/* Repeat Questions */}
                    <td className="py-4 px-6 text-stone-700 tabular-nums">
                      {agent.repeat_question_rate.toFixed(1)}
                    </td>

                    {/* Avg Score */}
                    <td className="py-4 px-6">
                      <span className={`font-bold px-2.5 py-0.5 rounded-full text-[11px] border tabular-nums ${
                        agent.avg_attention_score >= 60
                          ? 'bg-orange-100 text-orange-900 border-orange-300'
                          : agent.avg_attention_score >= 35
                          ? 'bg-amber-100 text-amber-900 border-amber-300'
                          : 'bg-emerald-100 text-emerald-900 border-emerald-300'
                      }`}>
                        {agent.avg_attention_score} / 100
                      </span>
                    </td>

                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

    </div>
  );
};
