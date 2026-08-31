import React from 'react';
import { ActiveTab } from '../types';
import {
  Radar, Users, TrendingUp, UserCheck, HeartPulse,
  Activity, Search, Sparkles
} from 'lucide-react';

interface NavbarProps {
  activeTab: ActiveTab;
  setActiveTab: (tab: ActiveTab) => void;
  onOpenSandbox: () => void;
  onOpenSearch: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  setActiveTab,
  onOpenSandbox,
  onOpenSearch,
}) => {
  const navItems: { id: ActiveTab; label: string; icon: React.ReactNode }[] = [
    { id: 'queue', label: 'Radar Queue', icon: <Radar className="w-3.5 h-3.5" /> },
    { id: 'customers', label: 'Customer Radar', icon: <Users className="w-3.5 h-3.5 text-amber-800" /> },
    { id: 'trending', label: 'Trending', icon: <TrendingUp className="w-3.5 h-3.5" /> },
    { id: 'agents', label: 'Agent QA', icon: <UserCheck className="w-3.5 h-3.5" /> },
    { id: 'wellness', label: 'Wellness', icon: <HeartPulse className="w-3.5 h-3.5 text-rose-700" /> },
    { id: 'diagnostics', label: 'Flywheel', icon: <Activity className="w-3.5 h-3.5 text-emerald-800" /> },
  ];

  return (
    <header className="sticky top-0 z-40 w-full bg-[#f4f1ea]/85 backdrop-blur-2xl border-b border-[rgba(120,110,95,0.15)] transition-all shadow-xs">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        
        {/* Brand Identifier */}
        <div
          className="flex items-center gap-3 cursor-pointer shrink-0 apple-btn-active select-none"
          onClick={() => setActiveTab('queue')}
        >
          <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-emerald-800 to-emerald-950 flex items-center justify-center shadow-sm text-white">
            <Radar className="w-4 h-4 text-emerald-100" />
          </div>
          <div className="flex items-center gap-2">
            <span className="font-bold text-sm tracking-tight text-stone-900">Audient AI</span>
            <span className="text-[10px] uppercase font-extrabold tracking-wider px-2 py-0.5 rounded-full bg-emerald-100/70 text-emerald-900 border border-emerald-300/50">
              PRO
            </span>
          </div>
        </div>

        {/* Segmented Nav Control */}
        <nav className="hidden md:flex items-center gap-1 bg-[#eae5db]/90 p-1 rounded-2xl border border-[rgba(120,110,95,0.15)] shadow-inner">
          {navItems.map((item) => {
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl text-xs font-medium transition-all apple-btn-active ${
                  isActive
                    ? 'bg-[#faf8f4] text-stone-900 font-bold shadow-xs'
                    : 'text-stone-600 hover:text-stone-900 hover:bg-[#f4f1ea]'
                }`}
              >
                {item.icon}
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        {/* Action Controls */}
        <div className="flex items-center gap-2.5 shrink-0">
          <button
            onClick={onOpenSearch}
            className="flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-[#eae5db]/80 hover:bg-[#ded8cb] border border-[rgba(120,110,95,0.18)] text-xs text-stone-700 hover:text-stone-900 transition-all apple-btn-active"
          >
            <Search className="w-3.5 h-3.5 text-stone-500" />
            <span className="hidden sm:inline font-medium">Search</span>
            <kbd className="text-[9px] bg-[#faf8f4] px-1.5 py-0.5 rounded border border-[rgba(120,110,95,0.2)] text-stone-600 font-mono shadow-2xs">⌘K</kbd>
          </button>

          <button
            onClick={onOpenSandbox}
            className="flex items-center gap-1.5 px-4 py-1.5 rounded-full bg-gradient-to-r from-emerald-800 to-emerald-900 hover:from-emerald-700 hover:to-emerald-800 text-white font-bold text-xs shadow-md shadow-emerald-950/20 transition-all apple-btn-active"
          >
            <Sparkles className="w-3.5 h-3.5 fill-emerald-200 text-emerald-200" />
            <span>Judge Sandbox</span>
          </button>
        </div>

      </div>
    </header>
  );
};
