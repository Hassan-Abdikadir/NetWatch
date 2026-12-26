from fastapi import APIRouter

from app.api.v1.endpoints import (
    alerts,
    auth,
    branches,
    devices,
    discovery,
    incidents,
    monitoring,
    organizations,
    reports,
    topology,
    users,
)

api_v1_router = APIRouter()
api_v1_router.include_router(auth.router)
api_v1_router.include_router(users.router)
api_v1_router.include_router(organizations.router)
api_v1_router.include_router(branches.router)
api_v1_router.include_router(devices.router)
api_v1_router.include_router(discovery.router)
api_v1_router.include_router(monitoring.router)
api_v1_router.include_router(topology.router)
api_v1_router.include_router(alerts.router)
api_v1_router.include_router(incidents.router)
api_v1_router.include_router(reports.router)
