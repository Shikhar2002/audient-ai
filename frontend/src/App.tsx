import React, { useState, useEffect } from 'react';
import { ActiveTab, CustomerSummary, AttentionQueueItem, TrendingIssue, AgentStats, AgentBurnout } from './types';
import { getCustomers, getAttentionQueue, getTrendingIssues, getAgents, getWellnessBoard } from './api';
import { Navbar } from './components/Navbar';
import { AttentionQueue } from './components/AttentionQueue';
import { CustomerDirectory } from './components/CustomerDirectory';
import { CustomerDetail } from './components/CustomerDetail';
import { PerCallInspector } from './components/PerCallInspector';
import { TrendingIssues } from './components/TrendingIssues';
import { AgentPerformance } from './components/AgentPerformance';
import { WellnessBoard } from './components/WellnessBoard';
import { SystemDiagnostics } from './components/SystemDiagnostics';
import { CommandPalette } from './components/CommandPalette';
import { JudgeSandboxModal } from './components/JudgeSandboxModal';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<ActiveTab>('queue');
  const [selectedCallId, setSelectedCallId] = useState<string | null>(null);
  const [selectedCustomerId, setSelectedCustomerId] = useState<string | null>(null);

  // Global cached data
  const [customers, setCustomers] = useState<CustomerSummary[]>([]);
  const [queue, setQueue] = useState<AttentionQueueItem[]>([]);
  const [trending, setTrending] = useState<TrendingIssue[]>([]);
  const [agents, setAgents] = useState<AgentStats[]>([]);
  const [wellness, setWellness] = useState<AgentBurnout[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  // Modals
  const [isSandboxOpen, setIsSandboxOpen] = useState(false);
  const [isSearchOpen, setIsSearchOpen] = useState(false);

  useEffect(() => {
    loadAllData();
  }, []);

  const loadAllData = async () => {
    setLoading(true);
    try {
      const [custData, queueData, trendData, agtData, wellData] = await Promise.all([
        getCustomers(),
        getAttentionQueue(),
        getTrendingIssues(),
        getAgents(),
        getWellnessBoard()
      ]);
      setCustomers(custData);
      setQueue(queueData);
      setTrending(trendData);
      setAgents(agtData);
      setWellness(wellData);
    } catch (e) {
      console.error('Failed to load initial data', e);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectCall = (callId: string) => {
    setSelectedCallId(callId);
    setActiveTab('inspector');
  };

  const handleSelectCustomer = (customerId: string) => {
    setSelectedCustomerId(customerId);
    setActiveTab('customers');
  };

  const handleSandboxSuccess = (callId: string) => {
    loadAllData();
    handleSelectCall(callId);
  };

  return (
    <div className="min-h-screen bg-background text-stone-800 flex flex-col font-sans">
      
      {/* Top Navigation */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={(tab) => {
          setActiveTab(tab);
          if (tab !== 'inspector') setSelectedCallId(null);
          if (tab !== 'customers') setSelectedCustomerId(null);
        }}
        onOpenSandbox={() => setIsSandboxOpen(true)}
        onOpenSearch={() => setIsSearchOpen(true)}
      />

      {/* Main Content Viewport */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        
        {/* Tab 1: Attention Queue (Default Landing) */}
        {activeTab === 'queue' && (
          <AttentionQueue
            queue={queue}
            onSelectCall={handleSelectCall}
            loading={loading}
            onRefresh={loadAllData}
          />
        )}

        {/* Tab 2: Customers (Directory or Detail) */}
        {activeTab === 'customers' && (
          selectedCustomerId ? (
            <CustomerDetail
              customerId={selectedCustomerId}
              onBack={() => setSelectedCustomerId(null)}
              onSelectCall={handleSelectCall}
            />
          ) : (
            <CustomerDirectory
              customers={customers}
              onSelectCustomer={(id) => setSelectedCustomerId(id)}
              onSelectCall={handleSelectCall}
              loading={loading}
            />
          )
        )}

        {/* Tab 3: Trending Issues */}
        {activeTab === 'trending' && (
          <TrendingIssues
            issues={trending}
            loading={loading}
          />
        )}

        {/* Tab 4: Agent QA & Performance */}
        {activeTab === 'agents' && (
          <AgentPerformance
            agents={agents}
            loading={loading}
          />
        )}

        {/* Tab 5: Agent Wellness Board */}
        {activeTab === 'wellness' && (
          <WellnessBoard
            agents={wellness}
            loading={loading}
          />
        )}

        {/* Tab 6: Self-Learning Diagnostics */}
        {activeTab === 'diagnostics' && (
          <SystemDiagnostics />
        )}

        {/* Tab 7: Per-Call Inspector (The Money View) */}
        {activeTab === 'inspector' && selectedCallId && (
          <PerCallInspector
            callId={selectedCallId}
            onBack={() => {
              setSelectedCallId(null);
              setActiveTab('queue');
            }}
          />
        )}

      </main>

      {/* ⌘K Command Palette */}
      <CommandPalette
        isOpen={isSearchOpen}
        onClose={() => setIsSearchOpen(false)}
        customers={customers}
        queue={queue}
        onSelectCustomer={handleSelectCustomer}
        onSelectCall={handleSelectCall}
      />

      {/* Judge's Sandbox Live Upload Modal */}
      <JudgeSandboxModal
        isOpen={isSandboxOpen}
        onClose={() => setIsSandboxOpen(false)}
        onSuccess={handleSandboxSuccess}
      />

    </div>
  );
};
export default App;
