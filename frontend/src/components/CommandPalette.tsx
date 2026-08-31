import React, { useState, useEffect } from 'react';
import { Search, X, User, PhoneCall } from 'lucide-react';
import { CustomerSummary, AttentionQueueItem } from '../types';

interface CommandPaletteProps {
  isOpen: boolean;
  onClose: () => void;
  customers: CustomerSummary[];
  queue: AttentionQueueItem[];
  onSelectCustomer: (customerId: string) => void;
  onSelectCall: (callId: string) => void;
}

export const CommandPalette: React.FC<CommandPaletteProps> = ({
  isOpen,
  onClose,
  customers,
  queue,
  onSelectCustomer,
  onSelectCall,
}) => {
  const [search, setSearch] = useState('');

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        isOpen ? onClose() : undefined;
      }
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const filteredCustomers = customers.filter(c =>
    c.name.toLowerCase().includes(search.toLowerCase())
  ).slice(0, 5);

  const filteredCalls = queue.filter(q =>
    q.call_id.toLowerCase().includes(search.toLowerCase()) ||
    q.customer_name.toLowerCase().includes(search.toLowerCase()) ||
    q.primary_reason.toLowerCase().includes(search.toLowerCase())
  ).slice(0, 5);

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center pt-24 px-4 bg-black/40 backdrop-blur-sm animate-apple-in">
      <div className="w-full max-w-xl bg-[#faf8f4] border border-[rgba(120,110,95,0.25)] rounded-3xl shadow-2xl overflow-hidden apple-glass">
        
        {/* Search Header */}
        <div className="flex items-center gap-3 px-5 py-4 border-b border-[rgba(120,110,95,0.12)]">
          <Search className="w-4 h-4 text-stone-400" />
          <input
            type="text"
            placeholder="Search customers, calls, keywords..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            autoFocus
            className="flex-1 bg-transparent text-sm text-stone-900 placeholder-stone-400 focus:outline-none"
          />
          <button onClick={onClose} className="text-stone-400 hover:text-stone-700 p-1.5 rounded-full hover:bg-[#eae5db]">
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Results Body */}
        <div className="max-h-80 overflow-y-auto p-3 space-y-3 bg-[#faf8f4]">
          
          {/* Customers Section */}
          {filteredCustomers.length > 0 && (
            <div>
              <p className="text-[10px] font-bold uppercase tracking-wider text-stone-500 px-3 py-1">Customers</p>
              {filteredCustomers.map(c => (
                <div
                  key={c.id}
                  onClick={() => { onSelectCustomer(c.id); onClose(); }}
                  className="flex items-center justify-between px-3.5 py-2.5 rounded-2xl hover:bg-[#f2eee5] cursor-pointer text-xs transition-colors"
                >
                  <div className="flex items-center gap-2.5">
                    <User className="w-3.5 h-3.5 text-stone-400" />
                    <span className="font-semibold text-stone-800">{c.name}</span>
                  </div>
                  <span className="text-[10px] text-stone-500">{c.call_count} calls</span>
                </div>
              ))}
            </div>
          )}

          {/* Calls Section */}
          {filteredCalls.length > 0 && (
            <div>
              <p className="text-[10px] font-bold uppercase tracking-wider text-stone-500 px-3 py-1">High-Attention Calls</p>
              {filteredCalls.map(q => (
                <div
                  key={q.call_id}
                  onClick={() => { onSelectCall(q.call_id); onClose(); }}
                  className="flex items-center justify-between px-3.5 py-2.5 rounded-2xl hover:bg-[#f2eee5] cursor-pointer text-xs transition-colors"
                >
                  <div className="flex items-center gap-2.5">
                    <PhoneCall className="w-3.5 h-3.5 text-amber-700" />
                    <div>
                      <p className="font-semibold text-stone-900">{q.call_id} — {q.customer_name}</p>
                      <p className="text-[11px] text-stone-500 truncate max-w-sm">{q.primary_reason}</p>
                    </div>
                  </div>
                  <span className="tabular-nums font-bold text-xs text-orange-950 bg-orange-100 px-2.5 py-0.5 rounded-full border border-orange-300">
                    {q.attention_score}
                  </span>
                </div>
              ))}
            </div>
          )}

          {filteredCustomers.length === 0 && filteredCalls.length === 0 && (
            <div className="py-8 text-center text-xs text-stone-400">
              No matching records found.
            </div>
          )}

        </div>

      </div>
    </div>
  );
};
