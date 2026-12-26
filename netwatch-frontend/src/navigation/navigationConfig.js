import {
  Activity,
  AlertTriangle,
  BarChart3,
  Building2,
  FileText,
  Flame,
  LayoutDashboard,
  Network,
  Radar,
  Router,
  ScrollText,
  Server,
  Settings,
  ShieldCheck,
  Users,
  Wifi,
} from 'lucide-react';

export const navigationSections = [
  {
    title: 'OVERVIEW',
    items: [
      { label: 'Dashboard', path: '/dashboard', icon: LayoutDashboard, perm: 'dashboard:view' },
      { label: 'Live Monitoring', path: '/monitoring', icon: Activity, perm: 'monitoring:read' },
      { label: 'Network Topology', path: '/topology', icon: Network, perm: 'topology:read' },
    ],
  },
  {
    title: 'INFRASTRUCTURE',
    items: [
      { label: 'Devices', path: '/devices', icon: Router, perm: 'devices:read' },
      { label: 'Servers', path: '/servers', icon: Server, perm: 'servers:read' },
      { label: 'Network Discovery', path: '/discovery', icon: Radar, perm: 'discovery:read' },
      { label: 'Bandwidth', path: '/bandwidth', icon: Wifi, perm: 'bandwidth:read' },
    ],
  },
  {
    title: 'OPERATIONS',
    items: [
      { label: 'Alerts', path: '/alerts', icon: AlertTriangle, perm: 'alerts:read' },
      { label: 'Incidents', path: '/incidents', icon: Flame, perm: 'incidents:read' },
      { label: 'Logs', path: '/logs', icon: ScrollText, perm: 'logs:read' },
    ],
  },
  {
    title: 'INSIGHTS',
    items: [
      { label: 'Analytics', path: '/analytics', icon: BarChart3, perm: 'analytics:read' },
      { label: 'Reports', path: '/reports', icon: FileText, perm: 'reports:read' },
    ],
  },
  {
    title: 'ADMINISTRATION',
    items: [
      { label: 'Users', path: '/users', icon: Users, perm: 'users:read' },
      { label: 'Organizations', path: '/organizations', icon: Building2, perm: 'organizations:read' },
      { label: 'Audit Logs', path: '/audit-logs', icon: ShieldCheck, perm: 'audit:read' },
      { label: 'Settings', path: '/settings', icon: Settings, perm: 'settings:read' },
    ],
  },
];
