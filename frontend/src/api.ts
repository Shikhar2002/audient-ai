import axios from 'axios';
import {
  CustomerSummary, CustomerDetail, CallDetail,
  AttentionQueueItem, TrendingIssue, AgentStats,
  AgentBurnout, SystemAccuracy
} from './types';

const api = axios.create({
  baseURL: '/api',
});

export const getHealth = async () => {
  const { data } = await api.get('/health');
  return data;
};

export const getCustomers = async (query?: string, skip = 0, limit = 50): Promise<CustomerSummary[]> => {
  const { data } = await api.get('/customers', { params: { q: query, skip, limit } });
  return data;
};

export const getCustomerFrequencyRadar = async (window = 'all') => {
  const { data } = await api.get('/customers/frequency-radar', { params: { window } });
  return data;
};

export const getCustomerHistory = async (customerId: string): Promise<CustomerDetail> => {
  const { data } = await api.get(`/customers/${customerId}/calls`);
  return data;
};

export const getCallDetail = async (callId: string): Promise<CallDetail> => {
  const { data } = await api.get(`/calls/${callId}`);
  return data;
};

export const getAttentionQueue = async (minScore = 0, limit = 50): Promise<AttentionQueueItem[]> => {
  const { data } = await api.get('/attention-queue', { params: { min_score: minScore, limit } });
  return data;
};

export const getTrendingIssues = async (): Promise<TrendingIssue[]> => {
  const { data } = await api.get('/trending-issues');
  return data;
};

export const getAgents = async (): Promise<AgentStats[]> => {
  const { data } = await api.get('/agents');
  return data;
};

export const getWellnessBoard = async (): Promise<AgentBurnout[]> => {
  const { data } = await api.get('/agent-wellness-board');
  return data;
};

export const submitFeedback = async (callId: string, field: string, oldValue: string, newValue: string, correctedBy = 'manager') => {
  const { data } = await api.post('/feedback', {
    call_id: callId,
    field,
    old_value: oldValue,
    new_value: newValue,
    corrected_by: correctedBy
  });
  return data;
};

export const getSystemAccuracy = async (): Promise<SystemAccuracy> => {
  const { data } = await api.get('/system/accuracy');
  return data;
};

export const getCustomVocabulary = async (): Promise<{ vocabulary: string[] }> => {
  const { data } = await api.get('/system/vocabulary');
  return data;
};

export const triggerCouncil = async (callId: string) => {
  const { data } = await api.post(`/calls/${callId}/council`);
  return data;
};

export const uploadSandboxCall = async (file: File, customerName?: string, agentName?: string) => {
  const formData = new FormData();
  formData.append('file', file);
  if (customerName) formData.append('customer_name', customerName);
  if (agentName) formData.append('agent_name', agentName);
  
  const { data } = await api.post('/ingest', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return data;
};
