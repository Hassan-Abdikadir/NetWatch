import { useQuery } from '@tanstack/react-query';
import { Background, Controls, Handle, MiniMap, Position, ReactFlow } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { PageHeader, StatusBadge } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';

function DeviceNode({ data }) {
  return (
    <div className="min-w-[190px] rounded-xl border border-[#087F8C]/60 bg-[#0B1D30] p-3 shadow-lg">
      <Handle type="target" position={Position.Top} className="!bg-[#087F8C]" />
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-bold text-white">{data.label}</span>
        <StatusBadge status={data.status} />
      </div>
      <p className="mt-1 font-mono text-[11px] text-slate-400">{data.ip_address}</p>
      <div className="mt-2 flex items-center justify-between text-[10px] text-slate-300">
        <span className="uppercase text-[#B7D96B]">{data.device_type}</span>
        <span>CPU {data.cpu ?? 0}% • {data.latency_ms ?? 0}ms</span>
      </div>
      <Handle type="source" position={Position.Bottom} className="!bg-[#B7D96B]" />
    </div>
  );
}

const nodeTypes = { deviceNode: DeviceNode };

export function TopologyPage() {
  const { data } = useQuery({
    queryKey: ['topology'],
    queryFn: async () => (await apiClient.get('/topology')).data,
  });

  return (
    <div className="space-y-4">
      <PageHeader
        title="Network Topology"
        description="Interactive infrastructure map showing device interconnections and live status."
      />
      <div className="h-[600px] overflow-hidden rounded-xl border border-slate-800/80 bg-[#0B1D30]">
        <ReactFlow
          nodes={data?.nodes || []}
          edges={data?.edges || []}
          nodeTypes={nodeTypes}
          fitView
        >
          <Background color="#1e293b" gap={20} />
          <Controls />
          <MiniMap nodeColor="#087F8C" maskColor="rgba(9, 21, 34, 0.75)" />
        </ReactFlow>
      </div>
    </div>
  );
}
