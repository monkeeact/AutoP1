import { useCallback, useEffect, useState } from 'react';
import ReactFlow, {
  Node,
  Edge,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  NodeTypes,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { useQuery } from '@tanstack/react-query';
import { supplierApi, productApi, Supplier, Product } from '../lib/api';
import { SupplierNode } from './nodes/SupplierNode';
import { ProductNode } from './nodes/ProductNode';

const nodeTypes: NodeTypes = {
  supplier: SupplierNode,
  product: ProductNode,
};

interface SupplyChainGraphProps {
  onNodeClick?: (node: Node) => void;
}

export function SupplyChainGraph({ onNodeClick }: SupplyChainGraphProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);

  const { data: suppliersData } = useQuery({
    queryKey: ['suppliers'],
    queryFn: () => supplierApi.list(),
  });

  const { data: productsData } = useQuery({
    queryKey: ['products'],
    queryFn: () => productApi.list(),
  });

  // Build graph from API data
  useEffect(() => {
    if (!suppliersData?.data || !productsData?.data) return;

    const suppliers = suppliersData.data.suppliers;
    const products = productsData.data.products;

    // Create supplier nodes
    const supplierNodes: Node[] = suppliers.map((supplier: Supplier, index: number) => ({
      id: supplier.id,
      type: 'supplier',
      data: supplier,
      position: {
        x: 100 + (index % 3) * 300,
        y: 100 + Math.floor(index / 3) * 200
      },
    }));

    // Create product nodes
    const productNodes: Node[] = products.map((product: Product, index: number) => ({
      id: product.id,
      type: 'product',
      data: product,
      position: {
        x: 500 + (index % 3) * 300,
        y: 100 + Math.floor(index / 3) * 200
      },
    }));

    setNodes([...supplierNodes, ...productNodes]);

    // Create edges (relationships)
    // In a real scenario, we'd fetch this from the graph API
    const newEdges: Edge[] = [];

    // For demo: connect some suppliers to products
    products.forEach((product: Product) => {
      const suppliersForProduct = suppliers.slice(0, Math.min(2, suppliers.length));
      suppliersForProduct.forEach((supplier: Supplier) => {
        newEdges.push({
          id: `${supplier.id}-${product.id}`,
          source: supplier.id,
          target: product.id,
          type: 'smoothstep',
          label: 'SUPPLIES',
          animated: true,
        });
      });
    });

    setEdges(newEdges);
  }, [suppliersData, productsData, setNodes, setEdges]);

  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges],
  );

  const handleNodeClick = useCallback(
    (_event: React.MouseEvent, node: Node) => {
      if (onNodeClick) {
        onNodeClick(node);
      }
    },
    [onNodeClick],
  );

  return (
    <div className="w-full h-full">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        onNodeClick={handleNodeClick}
        nodeTypes={nodeTypes}
        fitView
      >
        <Background />
        <Controls />
        <MiniMap
          nodeColor={(node) => {
            if (node.type === 'supplier') return '#3b82f6';
            if (node.type === 'product') return '#10b981';
            return '#6b7280';
          }}
        />
      </ReactFlow>
    </div>
  );
}
