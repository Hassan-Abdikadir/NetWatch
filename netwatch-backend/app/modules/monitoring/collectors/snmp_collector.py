from typing import Any, Dict, Optional

try:
    from pysnmp.hlapi.v3arch.asyncio import (
        CommunityData,
        ContextData,
        ObjectIdentity,
        ObjectType,
        SnmpEngine,
        UdpTransportTarget,
        get_cmd,
    )
    HAS_PYSNMP = True
except ImportError:
    HAS_PYSNMP = False


async def collect_snmp_sysinfo(
    ip_address: str, community: str = "public", port: int = 161, timeout: float = 2.0
) -> Optional[Dict[str, Any]]:
    """Query standard SNMPv2c sysDescr & sysUpTime OIDs if pysnmp is available."""
    if not HAS_PYSNMP:
        return None
    try:
        engine = SnmpEngine()
        err_indication, err_status, _, var_binds = await get_cmd(
            engine,
            CommunityData(community, mpModel=1),
            await UdpTransportTarget.create((ip_address, port), timeout=timeout, retries=1),
            ContextData(),
            ObjectType(ObjectIdentity("1.3.6.1.2.1.1.1.0")),  # sysDescr
            ObjectType(ObjectIdentity("1.3.6.1.2.1.1.3.0")),  # sysUpTime
        )
        if err_indication or err_status:
            return None
        return {
            "sys_descr": str(var_binds[0][1]),
            "sys_uptime": str(var_binds[1][1]),
        }
    except Exception:
        return None
