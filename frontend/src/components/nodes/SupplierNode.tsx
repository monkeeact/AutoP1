import { memo } from 'react';
import { Handle, Position, NodeProps } from 'reactflow';
import { Building2, Star } from 'lucide-react';
import { Supplier } from '../../lib/api';

export const SupplierNode = memo(({ data }: NodeProps<Supplier>) => {
  const supplier = data.properties;

  return (
    <div className="bg-white border-2 border-blue-500 rounded-lg shadow-lg p-4 min-w-[200px] hover:shadow-xl transition-shadow">
      <Handle type="target" position={Position.Top} />

      <div className="flex items-start gap-2 mb-2">
        <Building2 className="w-5 h-5 text-blue-500 flex-shrink-0" />
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-sm truncate text-gray-900">
            {supplier.name}
          </h3>
          <p className="text-xs text-gray-500">{supplier.location}</p>
        </div>
      </div>

      <div className="flex items-center gap-1 mb-2">
        <Star className="w-3 h-3 text-yellow-500 fill-yellow-500" />
        <span className="text-xs text-gray-700">{supplier.rating.toFixed(1)}</span>
        <span className="text-xs text-gray-500 ml-2">
          {(supplier.reliability_score * 100).toFixed(0)}% reliable
        </span>
      </div>

      <div className="flex flex-wrap gap-1">
        {supplier.tags?.slice(0, 2).map((tag: string) => (
          <span
            key={tag}
            className="text-xs px-2 py-0.5 bg-blue-100 text-blue-700 rounded"
          >
            {tag}
          </span>
        ))}
      </div>

      <Handle type="source" position={Position.Bottom} />
    </div>
  );
});

SupplierNode.displayName = 'SupplierNode';
