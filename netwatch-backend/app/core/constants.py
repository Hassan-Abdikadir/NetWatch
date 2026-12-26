from enum import Enum


class RoleSlug(str, Enum):
    SUPER_ADMIN = "super_admin"
    ORG_ADMIN = "org_admin"
    NETWORK_ADMIN = "network_admin"
    NETWORK_ENGINEER = "network_engineer"
    VIEWER = "viewer"


class DeviceType(str, Enum):
    ROUTER = "router"
    SWITCH = "switch"
    FIREWALL = "firewall"
    ACCESS_POINT = "access_point"
    SERVER = "server"
    OTHER = "other"


class DeviceStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    WARNING = "warning"
    CRITICAL = "critical"
    MAINTENANCE = "maintenance"
    UNKNOWN = "unknown"


class CredentialType(str, Enum):
    SNMP_V2C = "snmp_v2c"
    SNMP_V3 = "snmp_v3"
    SSH = "ssh"
    API = "api"
    AGENT = "agent"


class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AlertStatus(str, Enum):
    OPEN = "open"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"


class IncidentStatus(str, Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
    CLOSED = "closed"


class ScanStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    IGNORED = "ignored"


class CheckType(str, Enum):
    ICMP = "icmp"
    HTTP = "http"
    DNS = "dns"
    SNMP = "snmp"


# Default permissions per role
ROLE_PERMISSIONS_MAP = {
    RoleSlug.SUPER_ADMIN: ["*"],
    RoleSlug.ORG_ADMIN: [
        "dashboard:view",
        "organizations:read",
        "organizations:write",
        "branches:read",
        "branches:write",
        "users:read",
        "users:write",
        "devices:read",
        "devices:write",
        "discovery:read",
        "discovery:write",
        "monitoring:read",
        "monitoring:write",
        "servers:read",
        "bandwidth:read",
        "topology:read",
        "topology:write",
        "alerts:read",
        "alerts:write",
        "incidents:read",
        "incidents:write",
        "logs:read",
        "analytics:read",
        "reports:read",
        "reports:write",
        "audit:read",
        "settings:read",
        "settings:write",
    ],
    RoleSlug.NETWORK_ADMIN: [
        "dashboard:view",
        "branches:read",
        "devices:read",
        "devices:write",
        "discovery:read",
        "discovery:write",
        "monitoring:read",
        "monitoring:write",
        "servers:read",
        "bandwidth:read",
        "topology:read",
        "topology:write",
        "alerts:read",
        "alerts:write",
        "incidents:read",
        "incidents:write",
        "logs:read",
        "analytics:read",
        "reports:read",
        "reports:write",
    ],
    RoleSlug.NETWORK_ENGINEER: [
        "dashboard:view",
        "branches:read",
        "devices:read",
        "discovery:read",
        "monitoring:read",
        "servers:read",
        "bandwidth:read",
        "topology:read",
        "alerts:read",
        "alerts:write",
        "incidents:read",
        "incidents:write",
        "logs:read",
        "analytics:read",
        "reports:read",
    ],
    RoleSlug.VIEWER: [
        "dashboard:view",
        "branches:read",
        "devices:read",
        "monitoring:read",
        "servers:read",
        "bandwidth:read",
        "topology:read",
        "alerts:read",
        "incidents:read",
        "logs:read",
        "analytics:read",
        "reports:read",
    ],
}
