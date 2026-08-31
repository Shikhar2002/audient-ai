import React from 'react';
import { MoodPoint } from '../types';
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis,
  Tooltip, ReferenceLine, CartesianGrid
} from 'recharts';

interface DualMoodTimelineProps {
  moodTimeline: MoodPoint[];
  onSeek: (ms: number) => void;
}

export const DualMoodTimeline: React.FC<DualMoodTimelineProps> = ({
  moodTimeline,
  onSeek,
}) => {
  if (!moodTimeline || moodTimeline.length === 0) {
    return (
      <div className="apple-glass p-6 rounded-3xl text-center text-xs text-stone-400">
        No mood trajectory recorded for this call.
      </div>
    );
  }

  const chartData = moodTimeline.map(m => ({
    turn_index: m.turn_index,
    timestamp_ms: m.timestamp_ms,
    time_seconds: Math.round(m.timestamp_ms / 1000),
    customer_mood: m.speaker === 'customer' ? m.mood_value : undefined,
    agent_mood: m.speaker === 'agent' ? m.mood_value : undefined,
    speaker: m.speaker,
    is_shift_point: m.is_shift_point
  }));

  const moodLabels: Record<number, string> = {
    2: 'Very Positive (+2)',
    1: 'Positive (+1)',
    0: 'Neutral (0)',
    '-1': 'Negative (-1)',
    '-2': 'Very Negative (-2)',
  };

  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-[#faf8f4] border border-[rgba(120,110,95,0.2)] p-3 rounded-2xl shadow-md backdrop-blur-md text-xs space-y-1">
          <p className="font-bold text-stone-900 mb-1">
            Turn #{data.turn_index} ({data.time_seconds}s)
          </p>
          {data.customer_mood !== undefined && (
            <p className="text-amber-800 font-semibold">
              Customer: {moodLabels[data.customer_mood]}
            </p>
          )}
          {data.agent_mood !== undefined && (
            <p className="text-emerald-900 font-semibold">
              Representative: {moodLabels[data.agent_mood]}
            </p>
          )}
          {data.is_shift_point && (
            <p className="text-orange-700 font-bold mt-1 text-[11px]">
              ⚠️ Sentiment Escalation Point
            </p>
          )}
          <p className="text-[10px] text-stone-400 italic pt-1">Click to jump audio</p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="apple-glass p-6 rounded-3xl space-y-3">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-xs font-bold text-stone-900 tracking-tight flex items-center gap-2">
            <span>Dual-Mood Trajectory</span>
            <span className="text-[9px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full bg-[#eae5db] text-stone-700 border border-[rgba(120,110,95,0.15)]">
              Customer & Representative
            </span>
          </h3>
          <p className="text-[11px] text-stone-500">Synchronous turn-by-turn sentiment detecting empathy gaps and fatigue</p>
        </div>

        {/* Legend */}
        <div className="flex items-center gap-3 text-xs font-medium">
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-amber-600"></span>
            <span className="text-amber-900 text-[11px] font-semibold">Customer</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-800"></span>
            <span className="text-emerald-900 text-[11px] font-semibold">Representative</span>
          </div>
        </div>
      </div>

      {/* Chart */}
      <div className="h-44 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart
            data={chartData}
            onClick={(e) => {
              if (e && e.activePayload && e.activePayload.length) {
                const ts = e.activePayload[0].payload.timestamp_ms;
                onSeek(ts);
              }
            }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(120,110,95,0.1)" />
            <XAxis
              dataKey="time_seconds"
              stroke="#78716c"
              tickFormatter={(v) => `${v}s`}
              fontSize={10}
            />
            <YAxis
              domain={[-2.5, 2.5]}
              ticks={[-2, -1, 0, 1, 2]}
              stroke="#78716c"
              fontSize={10}
            />
            <Tooltip content={<CustomTooltip />} />
            <ReferenceLine y={0} stroke="rgba(120,110,95,0.25)" strokeDasharray="2 2" />

            {/* Customer Mood Line */}
            <Line
              type="monotone"
              dataKey="customer_mood"
              stroke="#b45309"
              strokeWidth={2.5}
              dot={{ r: 3.5, fill: '#b45309' }}
              activeDot={{ r: 5.5, fill: '#b45309' }}
              connectNulls
            />

            {/* Agent Mood Line */}
            <Line
              type="monotone"
              dataKey="agent_mood"
              stroke="#2d5a43"
              strokeWidth={2.5}
              dot={{ r: 3.5, fill: '#2d5a43' }}
              activeDot={{ r: 5.5, fill: '#2d5a43' }}
              connectNulls
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
