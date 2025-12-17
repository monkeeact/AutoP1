import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { approvalApi, ApprovalRequest } from '../lib/api';
import { formatCurrency, formatDate } from '../lib/utils';
import { CheckCircle, XCircle, Clock, AlertTriangle, MessageSquare } from 'lucide-react';

export function ApprovalQueue() {
  const [selectedApproval, setSelectedApproval] = useState<ApprovalRequest | null>(null);
  const [feedback, setFeedback] = useState('');
  const queryClient = useQueryClient();

  const { data: approvalsData, isLoading } = useQuery({
    queryKey: ['approvals', 'pending'],
    queryFn: () => approvalApi.list('pending'),
    refetchInterval: 5000, // Poll every 5 seconds
  });

  const approveMutation = useMutation({
    mutationFn: (id: string) =>
      approvalApi.approve(id, 'Optional approval comment'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['approvals'] });
      setSelectedApproval(null);
    },
  });

  const rejectMutation = useMutation({
    mutationFn: ({ id, feedback }: { id: string; feedback: string }) =>
      approvalApi.reject(id, feedback),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['approvals'] });
      setSelectedApproval(null);
      setFeedback('');
    },
  });

  if (isLoading) {
    return <div className="p-8">Loading approval queue...</div>;
  }

  const approvals = approvalsData?.data?.approvals || [];

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'urgent':
        return 'text-red-600 bg-red-50 border-red-200';
      case 'high':
        return 'text-orange-600 bg-orange-50 border-orange-200';
      case 'medium':
        return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      default:
        return 'text-blue-600 bg-blue-50 border-blue-200';
    }
  };

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Approval Queue</h1>
        <p className="text-gray-500 mt-1">
          Review and approve AI-generated purchase orders
        </p>
      </div>

      {approvals.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-12 text-center border border-gray-200">
          <CheckCircle className="w-16 h-16 text-green-500 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            All Caught Up!
          </h3>
          <p className="text-gray-500">
            No pending approvals at the moment.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {approvals.map((approval: ApprovalRequest) => (
            <div
              key={approval.id}
              className={`bg-white rounded-lg shadow border-l-4 ${
                approval.priority === 'urgent' ? 'border-l-red-500' :
                approval.priority === 'high' ? 'border-l-orange-500' :
                'border-l-yellow-500'
              }`}
            >
              <div className="p-6">
                {/* Header */}
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">
                        {approval.po_number}
                      </h3>
                      <span className={`px-2 py-1 rounded text-xs font-medium ${getPriorityColor(approval.priority)}`}>
                        {approval.priority}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600">
                      Supplier: <span className="font-medium">{approval.supplier_name}</span>
                    </p>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-gray-900">
                      {formatCurrency(approval.total_amount)}
                    </div>
                    <div className="text-xs text-gray-500 mt-1">
                      <Clock className="w-3 h-3 inline mr-1" />
                      {formatDate(approval.created_at)}
                    </div>
                  </div>
                </div>

                {/* Details */}
                <div className="bg-gray-50 rounded p-4 mb-4 space-y-2">
                  <div className="flex items-start gap-2">
                    <AlertTriangle className="w-4 h-4 text-yellow-600 flex-shrink-0 mt-0.5" />
                    <div className="text-sm">
                      <span className="font-medium text-gray-700">Reason: </span>
                      <span className="text-gray-600">{approval.reason}</span>
                    </div>
                  </div>

                  {approval.requires_approval_from && (
                    <div className="text-sm text-gray-600">
                      <span className="font-medium">Approver: </span>
                      {approval.requires_approval_from.replace(/_/g, ' ')}
                    </div>
                  )}

                  {approval.estimated_response_time && (
                    <div className="text-sm text-gray-600">
                      <span className="font-medium">SLA: </span>
                      {approval.estimated_response_time}
                    </div>
                  )}
                </div>

                {/* Agent Reasoning */}
                {approval.agent_reasoning && (
                  <div className="bg-blue-50 rounded p-4 mb-4">
                    <h4 className="text-sm font-semibold text-blue-900 mb-2">
                      AI Agent Reasoning
                    </h4>
                    <p className="text-sm text-blue-800">
                      {typeof approval.agent_reasoning === 'string'
                        ? approval.agent_reasoning
                        : approval.agent_reasoning.reasoning || 'Decision based on multi-criteria analysis'}
                    </p>
                  </div>
                )}

                {/* Actions */}
                <div className="flex gap-3">
                  <button
                    onClick={() => approveMutation.mutate(approval.id)}
                    disabled={approveMutation.isPending}
                    className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50"
                  >
                    <CheckCircle className="w-4 h-4" />
                    Approve
                  </button>

                  <button
                    onClick={() => setSelectedApproval(approval)}
                    className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg font-medium transition-colors"
                  >
                    <XCircle className="w-4 h-4" />
                    Reject with Feedback
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Reject Modal */}
      {selectedApproval && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl p-6 max-w-md w-full mx-4">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              Reject Purchase Order
            </h3>
            <p className="text-sm text-gray-600 mb-4">
              Please provide feedback to help the AI agent improve its decisions:
            </p>

            <textarea
              value={feedback}
              onChange={(e) => setFeedback(e.target.value)}
              placeholder="e.g., Too expensive, find a cheaper option..."
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent resize-none"
              rows={4}
            />

            <div className="flex gap-3 mt-4">
              <button
                onClick={() => {
                  setSelectedApproval(null);
                  setFeedback('');
                }}
                className="flex-1 px-4 py-2 bg-gray-200 hover:bg-gray-300 text-gray-800 rounded-lg font-medium transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  if (feedback.trim()) {
                    rejectMutation.mutate({
                      id: selectedApproval.id,
                      feedback: feedback.trim(),
                    });
                  }
                }}
                disabled={!feedback.trim() || rejectMutation.isPending}
                className="flex-1 px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50"
              >
                Submit Rejection
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
