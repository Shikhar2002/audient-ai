import React from 'react';
import { TrendingIssue } from '../types';
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis,
  Tooltip, CartesianGrid
} from 'recharts';
import { TrendingUp, ArrowUpRight, ArrowDownRight } from 'lucide-react';

interface TrendingIssuesProps {
  issues: TrendingIssue[];
  loading?: boolean;
}

export const TrendingIssues: React.FC<TrendingIssuesProps> = ({
  issues,
}) => {
  const chartData = issues.map(i => ({
    name: i.issue_category.replace(/_/g, ' '),
    current: i.count_current_period,
    previous: i.count_previous_period,
    resolved: i.resolved_count,
    delta: i.delta_percent,
    avg_attention: i.avg_attention_score
  }));

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-[#faf8f4] border border-[rgba(120,110,95,0.25)] p-3.5 rounded-2xl shadow-lg backdrop-blur-md text-xs space-y-1.5">
          <p className="font-bold text-stone-900 capitalize text-sm">{label}</p>
          <div className="flex items-center gap-2 text-emerald-950 font-semibold">
            <span className="w-2.5 h-2.5 rounded-full bg-[#2d5a43]" />
            <span>Current Period: <strong className="text-stone-900 font-bold">{payload[0]?.value} calls</strong></span>
          </div>
          <div className="flex items-center gap-2 text-amber-950 font-semibold">
            <span className="w-2.5 h-2.5 rounded-full bg-[#b45309]" />
            <span>Previous Benchmark: <strong className="text-stone-900 font-bold">{payload[1]?.value} calls</strong></span>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="space-y-6 animate-apple-in">
      
      {/* Header */}
      <div>
        <h2 className="text-sm font-bold text-stone-900 tracking-tight flex items-center gap-2">
          <span>Trending Support Topics</span>
          <TrendingUp className="w-4 h-4 text-emerald-800" />
        </h2>
        <p className="text-xs text-stone-500">Aggregated category volumes compared against previous benchmark period</p>
      </div>

      {/* Bar Chart Overview */}
      <div className="apple-glass p-6 rounded-3xl space-y-4">
        
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h3 className="text-[11px] font-bold uppercase tracking-wider text-stone-500">Category Volume Benchmark</h3>
          
          {/* High-Contrast Custom Legend */}
          <div className="flex items-center gap-4 bg-[#eeeae0] px-3.5 py-1.5 rounded-xl border border-[rgba(120,110,95,0.15)] text-xs">
            <div className="flex items-center gap-1.5">
              <span className="w-3 h-3 rounded-md bg-[#2d5a43]" />
              <span className="font-bold text-stone-900">Current Period</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="w-3 h-3 rounded-md bg-[#b45309]" />
              <span className="font-bold text-stone-900">Previous Period</span>
            </div>
          </div>
        </div>
        
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 10, right: 10, left: -25, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(120,110,95,0.15)" />
              <XAxis dataKey="name" stroke="#57534e" fontSize={11} fontWeight={600} angle={-15} textAnchor="end" />
              <YAxis stroke="#57534e" fontSize={11} fontWeight={600} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="current" name="Current Period" fill="#2d5a43" radius={[4, 4, 0, 0]} />
              <Bar dataKey="previous" name="Previous Period" fill="#b45309" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Breakdown Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {issues.map((issue) => {
          const isSurging = issue.delta_percent > 0;
          return (
            <div key={issue.issue_category} className="apple-glass-card p-5 rounded-2xl space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-stone-900 capitalize">
                  {issue.issue_category.replace(/_/g, ' ')}
                </span>
                <span className={`inline-flex items-center text-[10px] font-bold px-2 py-0.5 rounded-full ${
                  isSurging
                    ? 'bg-orange-100 text-orange-950 border border-orange-300'
                    : 'bg-emerald-100 text-emerald-950 border border-emerald-300'
                }`}>
                  {isSurging ? <ArrowUpRight className="w-3 h-3 mr-0.5" /> : <ArrowDownRight className="w-3 h-3 mr-0.5" />}
                  {Math.abs(issue.delta_percent)}%
                </span>
              </div>

              <div className="flex items-baseline justify-between text-xs pt-1">
                <span className="text-stone-500">Volume:</span>
                <span className="text-stone-900 font-bold tabular-nums">{issue.count_current_period} calls</span>
              </div>

              <div className="flex items-baseline justify-between text-xs">
                <span className="text-stone-500">Resolved:</span>
                <span className="text-emerald-900 font-bold tabular-nums">{issue.resolved_count}</span>
              </div>

              <div className="flex items-baseline justify-between text-xs">
                <span className="text-stone-500">Avg Risk Score:</span>
                <span className="text-amber-900 font-bold tabular-nums">{issue.avg_attention_score} / 100</span>
              </div>
            </div>
          );
        })}
      </div>

    </div>
  );
};
