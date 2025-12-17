import { useQuery } from '@tanstack/react-query';
import { X, Building2, Star, TrendingUp, AlertTriangle } from 'lucide-react';
import { supplierApi, procurementApi, Supplier } from '../lib/api';
import { formatCurrency, formatNumber } from '../lib/utils';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface SupplierDetailPanelProps {
  supplierId: string;
  onClose: () => void;
}

export function SupplierDetailPanel({ supplierId, onClose }: SupplierDetailPanelProps) {
  const { data: supplier } = useQuery({
    queryKey: ['supplier', supplierId],
    queryFn: () => supplierApi.get(supplierId),
  });

  const { data: performance } = useQuery({
    queryKey: ['supplier-performance', supplierId],
    queryFn: () => supplierApi.performance(supplierId),
  });

  const { data: riskAssessment } = useQuery({
    queryKey: ['risk-assessment', supplierId],
    queryFn: () => procurementApi.assessRisk(supplierId),
  });

  if (!supplier) return null;

  const props = supplier.data.properties;
  const perf = performance?.data;
  const risk = riskAssessment?.data?.assessment?.report?.risk_assessment;

  return (
    <div className="fixed right-0 top-0 h-full w-96 bg-white shadow-2xl border-l border-gray-200 overflow-y-auto z-50">
      <div className="sticky top-0 bg-white border-b border-gray-200 p-4 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Supplier Details</h2>
        <button
          onClick={onClose}
          className="p-1 hover:bg-gray-100 rounded"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <div className="p-4 space-y-6">
        {/* Basic Info */}
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Building2 className="w-6 h-6 text-blue-500" />
            <h3 className="font-semibold text-xl text-gray-900">{props.name}</h3>
          </div>

          <div className="space-y-2 text-sm">
            <div>
              <span className="text-gray-500">Location:</span>
              <span className="ml-2 text-gray-900">{props.location}</span>
            </div>
            <div>
              <span className="text-gray-500">Email:</span>
              <span className="ml-2 text-gray-900">{props.contact_email}</span>
            </div>
            <div>
              <span className="text-gray-500">Lead Time:</span>
              <span className="ml-2 text-gray-900">{props.lead_time_days} days</span>
            </div>
            <div>
              <span className="text-gray-500">Status:</span>
              <span className={`ml-2 px-2 py-0.5 rounded text-xs font-medium ${
                props.status === 'active'
                  ? 'bg-green-100 text-green-700'
                  : 'bg-gray-100 text-gray-700'
              }`}>
                {props.status}
              </span>
            </div>
          </div>
        </div>

        {/* Rating */}
        <div className="border-t pt-4">
          <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
            <Star className="w-4 h-4 text-yellow-500" />
            Performance Metrics
          </h4>
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-blue-50 p-3 rounded-lg">
              <div className="text-2xl font-bold text-blue-600">{props.rating.toFixed(1)}</div>
              <div className="text-xs text-gray-600">Rating / 5.0</div>
            </div>
            <div className="bg-green-50 p-3 rounded-lg">
              <div className="text-2xl font-bold text-green-600">
                {(props.reliability_score * 100).toFixed(0)}%
              </div>
              <div className="text-xs text-gray-600">Reliability</div>
            </div>
          </div>
        </div>

        {/* Performance Stats */}
        {perf && (
          <div className="border-t pt-4">
            <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-green-500" />
              Historical Performance
            </h4>
            <div className="space-y-3">
              <div>
                <div className="text-sm text-gray-500">Total Orders</div>
                <div className="text-xl font-semibold text-gray-900">
                  {formatNumber(perf.total_orders)}
                </div>
              </div>
              <div>
                <div className="text-sm text-gray-500">Total Value</div>
                <div className="text-xl font-semibold text-gray-900">
                  {formatCurrency(perf.total_value)}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Risk Assessment */}
        {risk && (
          <div className="border-t pt-4">
            <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-orange-500" />
              Risk Assessment
            </h4>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Overall Risk</span>
                <span className={`px-2 py-1 rounded text-xs font-medium ${
                  risk.overall_risk_level === 'low'
                    ? 'bg-green-100 text-green-700'
                    : risk.overall_risk_level === 'medium'
                    ? 'bg-yellow-100 text-yellow-700'
                    : 'bg-red-100 text-red-700'
                }`}>
                  {risk.overall_risk_level}
                </span>
              </div>
              <div className="text-sm text-gray-500">
                Risk Score: <span className="font-semibold text-gray-900">
                  {(risk.overall_risk_score * 100).toFixed(1)}%
                </span>
              </div>

              {risk.breakdown && (
                <div className="space-y-1 text-xs">
                  {Object.entries(risk.breakdown).map(([key, value]) => (
                    <div key={key} className="flex justify-between">
                      <span className="text-gray-500 capitalize">
                        {key.replace('_', ' ')}:
                      </span>
                      <span className="font-medium text-gray-700">
                        {((value as number) * 100).toFixed(0)}%
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* Certifications */}
        {props.certifications && props.certifications.length > 0 && (
          <div className="border-t pt-4">
            <h4 className="font-semibold text-gray-900 mb-2">Certifications</h4>
            <div className="flex flex-wrap gap-2">
              {props.certifications.map((cert: string) => (
                <span
                  key={cert}
                  className="px-2 py-1 bg-purple-100 text-purple-700 rounded text-xs"
                >
                  {cert}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Tags */}
        {props.tags && props.tags.length > 0 && (
          <div className="border-t pt-4">
            <h4 className="font-semibold text-gray-900 mb-2">Categories</h4>
            <div className="flex flex-wrap gap-2">
              {props.tags.map((tag: string) => (
                <span
                  key={tag}
                  className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-xs"
                >
                  {tag}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
