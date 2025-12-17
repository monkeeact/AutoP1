import { useQuery } from '@tanstack/react-query';
import { analyticsApi } from '../lib/api';
import { Building2, Package, FileText, TrendingUp } from 'lucide-react';
import { formatCurrency, formatNumber } from '../lib/utils';

export function Dashboard() {
  const { data: dashboardData } = useQuery({
    queryKey: ['dashboard'],
    queryFn: () => analyticsApi.dashboard(),
  });

  if (!dashboardData) {
    return <div className="p-8">Loading...</div>;
  }

  const stats = dashboardData.data;

  const cards = [
    {
      title: 'Active Suppliers',
      value: stats.suppliers.active,
      total: stats.suppliers.total,
      icon: Building2,
      color: 'blue',
    },
    {
      title: 'Products',
      value: stats.products.total,
      icon: Package,
      color: 'green',
    },
    {
      title: 'Purchase Orders',
      value: stats.purchase_orders.total,
      icon: FileText,
      color: 'purple',
    },
    {
      title: 'Total PO Value',
      value: formatCurrency(stats.purchase_orders.total_value),
      icon: TrendingUp,
      color: 'orange',
    },
  ];

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">
          Procurement Dashboard
        </h1>
        <p className="text-gray-500 mt-1">
          AI-powered autonomous procurement platform
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map((card) => {
          const Icon = card.icon;
          const colorClasses = {
            blue: 'bg-blue-50 text-blue-600',
            green: 'bg-green-50 text-green-600',
            purple: 'bg-purple-50 text-purple-600',
            orange: 'bg-orange-50 text-orange-600',
          }[card.color];

          return (
            <div
              key={card.title}
              className="bg-white rounded-lg shadow p-6 border border-gray-200"
            >
              <div className="flex items-center justify-between mb-4">
                <div className={`p-3 rounded-lg ${colorClasses}`}>
                  <Icon className="w-6 h-6" />
                </div>
              </div>
              <div>
                <div className="text-2xl font-bold text-gray-900">
                  {typeof card.value === 'number' ? formatNumber(card.value) : card.value}
                </div>
                <div className="text-sm text-gray-500 mt-1">
                  {card.title}
                  {card.total && (
                    <span className="ml-1">/ {card.total} total</span>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Knowledge Graph Stats */}
      <div className="bg-white rounded-lg shadow p-6 border border-gray-200">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          Knowledge Graph Statistics
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <div className="text-sm text-gray-500">Total Nodes</div>
            <div className="text-2xl font-bold text-gray-900">
              {formatNumber(stats.knowledge_graph.total_nodes)}
            </div>
          </div>
          <div>
            <div className="text-sm text-gray-500">Relationships</div>
            <div className="text-2xl font-bold text-gray-900">
              {formatNumber(stats.knowledge_graph.total_relationships)}
            </div>
          </div>
          <div>
            <div className="text-sm text-gray-500">Open Requirements</div>
            <div className="text-2xl font-bold text-gray-900">
              {formatNumber(stats.requirements.open)}
            </div>
          </div>
          <div>
            <div className="text-sm text-gray-500">Total Requirements</div>
            <div className="text-2xl font-bold text-gray-900">
              {formatNumber(stats.requirements.total)}
            </div>
          </div>
        </div>
      </div>

      {/* AI Agents Status */}
      <div className="bg-white rounded-lg shadow p-6 border border-gray-200">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          AI Agents Status
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[
            { name: 'Buyer Agent', status: 'operational' },
            { name: 'Negotiation Agent', status: 'operational' },
            { name: 'Market Intelligence Agent', status: 'operational' },
            { name: 'Risk Assessment Agent', status: 'operational' },
          ].map((agent) => (
            <div
              key={agent.name}
              className="flex items-center justify-between p-3 bg-gray-50 rounded"
            >
              <span className="text-sm font-medium text-gray-700">
                {agent.name}
              </span>
              <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded">
                {agent.status}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
