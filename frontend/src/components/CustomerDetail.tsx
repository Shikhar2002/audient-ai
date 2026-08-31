import React, { useEffect, useState } from 'react';
import { CustomerDetail as CustomerDetailType } from '../types';
import { getCustomerHistory } from '../api';
import { ArrowLeft, PhoneCall, CheckCircle2, AlertTriangle, ChevronRight } from 'lucide-react';

interface CustomerDetailProps {
  customerId: string;
  onBack: () => void;
  onSelectCall: (callId: string) => void;
}

export const CustomerDetail: React.FC<CustomerDetailProps> = ({
  customerId,
  onBack,
  onSelectCall,
}) => {
  const [detail, setDetail] = useState<CustomerDetailType | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadCustomer();
  }, [customerId]);

  const loadCustomer = async () => {
    setLoading(true);
    try {
      const data = await getCustomerHistory(customerId);
      setDetail(data);
    } catch (e) {
      console.error('Failed to load customer calls', e);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="py-28 text-center text-stone-400 text-sm animate-pulse">
        Loading customer interaction history...
      </div>
    );
  }

  if (!detail) {
    return (
      <div className="py-20 text-center space-y-4">
        <p className="text-stone-500 text-sm">Customer profile not found.</p>
        <button onClick={onBack} className="text-xs text-emerald-800 font-semibold hover:underline apple-btn-active">
          Return to Directory
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-apple-in">
      
      {/* Header */}
      <div className="flex items-center gap-3">
        <button
          onClick={onBack}
          className="p-2.5 rounded-2xl bg-[#faf8f4] border border-[rgba(120,110,95,0.18)] text-stone-600 hover:text-stone-900 hover:border-[rgba(120,110,95,0.3)] transition-all apple-btn-active shadow-2xs"
        >
          <ArrowLeft className="w-4 h-4" />
        </button>
        <div>
          <h1 className="text-lg font-bold text-stone-900 tracking-tight">{detail.name}</h1>
          <p className="text-xs text-stone-500">Total Interactions: <span className="text-stone-900 font-semibold">{detail.total_calls}</span></p>
        </div>
      </div>

      {/* Calls Timeline List */}
      <div className="apple-glass rounded-3xl overflow-hidden shadow-xs">
        <div className="px-6 py-4 border-b border-[rgba(120,110,95,0.12)] bg-[#faf8f4]/95">
          <h2 className="text-xs font-bold text-stone-900 uppercase tracking-wider">Chronological Call Records</h2>
          <p className="text-[11px] text-stone-500">Every recording, summary, and resolution status for this customer</p>
        </div>

        {detail.calls.length === 0 ? (
          <div className="py-16 text-center text-xs text-stone-400">
            No completed calls found for this customer.
          </div>
        ) : (
          <div className="divide-y divide-[rgba(120,110,95,0.08)] bg-[#faf8f4]">
            {detail.calls.map((call) => (
              <div
                key={call.call_id}
                onClick={() => onSelectCall(call.call_id)}
                className="p-5 hover:bg-[#f2eee5]/80 cursor-pointer transition-colors space-y-2 group"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <PhoneCall className="w-3.5 h-3.5 text-stone-400" />
                    <span className="font-semibold text-stone-900 group-hover:text-emerald-800 transition-colors text-xs">
                      Call {call.call_id}
                    </span>
                    <span className="text-xs text-stone-500">• Handled by {call.agent_name}</span>
                  </div>

                  <div className="flex items-center gap-2.5">
                    {call.attention_score !== undefined && call.attention_score !== null && (
                      <span className="text-xs font-bold text-stone-800 bg-[#eae5db] px-2.5 py-0.5 rounded-full border border-[rgba(120,110,95,0.15)] tabular-nums">
                        Score: {call.attention_score}
                      </span>
                    )}

                    {call.resolved ? (
                      <span className="inline-flex items-center gap-1 text-[11px] text-emerald-800 font-semibold">
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-700" /> Resolved
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-[11px] text-orange-800 font-semibold">
                        <AlertTriangle className="w-3.5 h-3.5 text-orange-700" /> Escalated
                      </span>
                    )}
                  </div>
                </div>

                <p className="text-xs text-stone-800 leading-relaxed font-serif">
                  "{call.summary || 'Summary pending analysis...'}"
                </p>

                <div className="flex items-center justify-between text-[11px] text-stone-500 pt-1">
                  <span>Category: <span className="text-stone-700 font-medium">{call.issue_category?.replace(/_/g, ' ') || 'General'}</span></span>
                  <div className="inline-flex items-center gap-1 text-stone-500 group-hover:text-stone-900 font-semibold group-hover:translate-x-0.5 transition-all">
                    <span>Inspect Call</span>
                    <ChevronRight className="w-3.5 h-3.5" />
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

    </div>
  );
};
