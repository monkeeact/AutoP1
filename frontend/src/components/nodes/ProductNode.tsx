import { memo } from 'react';
import { Handle, Position, NodeProps } from 'reactflow';
import { Package } from 'lucide-react';
import { Product } from '../../lib/api';
import { formatCurrency } from '../../lib/utils';

export const ProductNode = memo(({ data }: NodeProps<Product>) => {
  const product = data.properties;

  return (
    <div className="bg-white border-2 border-green-500 rounded-lg shadow-lg p-4 min-w-[200px] hover:shadow-xl transition-shadow">
      <Handle type="target" position={Position.Top} />

      <div className="flex items-start gap-2 mb-2">
        <Package className="w-5 h-5 text-green-500 flex-shrink-0" />
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-sm truncate text-gray-900">
            {product.name}
          </h3>
          <p className="text-xs text-gray-500">{product.sku}</p>
        </div>
      </div>

      <div className="mb-2">
        <p className="text-sm font-semibold text-green-600">
          {formatCurrency(product.current_price)}
        </p>
        <p className="text-xs text-gray-500">{product.category}</p>
      </div>

      <Handle type="source" position={Position.Bottom} />
    </div>
  );
});

ProductNode.displayName = 'ProductNode';
