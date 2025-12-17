import { useState } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Node } from 'reactflow';
import { SupplyChainGraph } from './components/SupplyChainGraph';
import { Dashboard } from './components/Dashboard';
import { SupplierDetailPanel } from './components/SupplierDetailPanel';
import { ApprovalQueue } from './components/ApprovalQueue';
import { Network, LayoutDashboard, CheckSquare } from 'lucide-react';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

type View = 'dashboard' | 'graph' | 'approvals';

function App() {
  const [view, setView] = useState<View>('dashboard');
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);

  const handleNodeClick = (node: Node) => {
    setSelectedNode(node);
  };

  const handleCloseSidebar = () => {
    setSelectedNode(null);
  };

  return (
    <QueryClientProvider client={queryClient}>
      <div className="h-screen w-screen flex flex-col bg-gray-100">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-6 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                AI Autonomous Procurement Platform
              </h1>
              <p className="text-sm text-gray-500">
                Intelligent supply chain management with knowledge graphs
              </p>
            </div>

            {/* View Toggle */}
            <div className="flex gap-2">
              <button
                onClick={() => setView('dashboard')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-colors ${
                  view === 'dashboard'
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                <LayoutDashboard className="w-4 h-4" />
                Dashboard
              </button>
              <button
                onClick={() => setView('graph')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-colors ${
                  view === 'graph'
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                <Network className="w-4 h-4" />
                Supply Chain Graph
              </button>
              <button
                onClick={() => setView('approvals')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-colors ${
                  view === 'approvals'
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                <CheckSquare className="w-4 h-4" />
                Approvals
              </button>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="flex-1 overflow-hidden relative">
          {view === 'dashboard' && (
            <div className="h-full overflow-y-auto">
              <Dashboard />
            </div>
          )}

          {view === 'graph' && (
            <SupplyChainGraph onNodeClick={handleNodeClick} />
          )}

          {view === 'approvals' && (
            <div className="h-full overflow-y-auto">
              <ApprovalQueue />
            </div>
          )}

          {/* Side Panel */}
          {selectedNode && selectedNode.type === 'supplier' && (
            <SupplierDetailPanel
              supplierId={selectedNode.id}
              onClose={handleCloseSidebar}
            />
          )}
        </main>
      </div>
    </QueryClientProvider>
  );
}

export default App;
