export type ActiveTab = 'queue' | 'customers' | 'trending' | 'agents' | 'wellness' | 'diagnostics' | 'inspector';

export interface Turn {
  turn_index: number;
  speaker: 'agent' | 'customer';
  start_ms: number;
  end_ms: number;
  text: string;
}

export interface MoodPoint {
  turn_index: number;
  speaker: 'agent' | 'customer';
  mood_value: number;
  timestamp_ms: number;
  is_shift_point: boolean;
}

export interface Citation {
  analysis_field: string;
  turn_index: number;
  quoted_text: string;
  match_score: number;
  timestamp_ms: number;
}

export interface CallMetrics {
  talk_time_ratio: number;
  longest_silence_ms: number;
  interruption_count: number;
  repeat_question_count: number;
  total_duration_ms: number;
  agent_talk_ms: number;
  customer_talk_ms: number;
}

export interface Analysis {
  intent: string;
  issue_category: string;
  resolved: boolean;
  summary: string;
  attention_score: number;
  attention_breakdown: Record<string, number>;
  primary_reason: string;
  mood_shift_turn_index?: number;
  mood_shift_timestamp_ms?: number;
  mood_shift_description?: string;
  citations: Citation[];
}

export interface CallDetail {
  call_id: string;
  customer_id: string;
  customer_name: string;
  agent_id: string;
  agent_name: string;
  audio_url: string;
  start_time?: string;
  end_time?: string;
  duration_ms: number;
  pipeline_status: string;
  turns: Turn[];
  mood_timeline: MoodPoint[];
  analysis?: Analysis;
  metrics?: CallMetrics;
}

export interface CustomerSummary {
  id: string;
  name: string;
  call_count: number;
  latest_call_date?: string;
  avg_attention_score?: number;
  risk_level: 'low' | 'medium' | 'high';
}

export interface CustomerCallSummary {
  call_id: string;
  agent_name: string;
  start_time?: string;
  duration_ms: number;
  attention_score?: number;
  issue_category?: string;
  resolved?: boolean;
  summary?: string;
  audio_url: string;
}

export interface CustomerDetail {
  id: string;
  name: string;
  total_calls: number;
  calls: CustomerCallSummary[];
}

export interface CustomerFrequencyBreakdown {
  last_30m: number;
  last_60m: number;
  last_3h: number;
  last_6h: number;
  last_24h: number;
  last_7d: number;
}

export interface CustomerFrequencyItem {
  customer_id: string;
  customer_name: string;
  total_calls: number;
  window_count: number;
  frequency: CustomerFrequencyBreakdown;
  topics: string[];
  latest_topic: string;
  latest_summary: string;
  latest_resolved: boolean;
  latest_score: number;
  latest_mood: number;
  frustration_status: 'escalating' | 'frustrated' | 'stable' | 'satisfied';
  frustration_label: string;
  experience_rating: string;
  urgency: 'critical' | 'high' | 'normal';
  latest_call_id: string;
  latest_call_date: string;
}

export interface AttentionQueueItem {
  call_id: string;
  customer_id: string;
  customer_name: string;
  agent_name: string;
  attention_score: number;
  primary_reason: string;
  issue_category: string;
  resolved: boolean;
  summary: string;
  duration_ms: number;
  start_time?: string;
  mood_shift_timestamp_ms?: number;
  audio_url: string;
}

export interface TrendingIssue {
  issue_category: string;
  count_current_period: number;
  count_previous_period: number;
  delta_percent: number;
  resolved_count: number;
  avg_attention_score: number;
}

export interface AgentStats {
  agent_id: string;
  agent_name: string;
  total_calls: number;
  avg_handle_time_ms: number;
  resolution_rate: number;
  avg_attention_score: number;
  repeat_question_rate: number;
}

export interface AgentBurnout {
  agent_id: string;
  agent_name: string;
  consecutive_high_risk: number;
  recent_scores: number[];
  agent_mood_trend: number;
  risk_level: 'normal' | 'watch' | 'critical';
}

export interface SystemAccuracy {
  total_calls_analyzed: number;
  total_corrections: number;
  system_accuracy_percent: number;
  corrections_by_field: Record<string, number>;
}
