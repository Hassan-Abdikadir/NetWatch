import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.database.connection import AsyncSessionLocal, init_db
from app.main import app
from scripts.seed_database import seed_if_empty


@pytest_asyncio.fixture
async def client():
    await init_db()
    async with AsyncSessionLocal() as db:
        await seed_if_empty(db)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    res = await client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_login_and_dashboard_flow(client: AsyncClient):
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@netwatch.io", "password": "NetWatch@2026"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Dashboard overview
    ov = await client.get("/api/v1/dashboard/overview", headers=headers)
    assert ov.status_code == 200
    assert ov.json()["kpis"]["total_devices"] >= 7

    # Devices list & poll
    devs = await client.get("/api/v1/devices", headers=headers)
    assert devs.status_code == 200
    assert len(devs.json()) >= 7

    poll = await client.post("/api/v1/monitoring/poll-now", headers=headers)
    assert poll.status_code == 200
    assert poll.json()["polled_devices"] >= 7

    # Topology
    topo = await client.get("/api/v1/topology", headers=headers)
    assert topo.status_code == 200
    assert len(topo.json()["nodes"]) >= 7
    assert len(topo.json()["edges"]) >= 6

    # Discovery scan
    scan = await client.post("/api/v1/discovery/scans", json={"cidr": "10.0.50.0/29"}, headers=headers)
    assert scan.status_code == 200
    assert scan.json()["hosts_found"] >= 1

    # PDF & CSV Reports
    csv_res = await client.get("/api/v1/reports/export/devices.csv", headers=headers)
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]

    pdf_res = await client.get("/api/v1/reports/export/devices.pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert pdf_res.content[:4] == b"%PDF"


@pytest.mark.asyncio
async def test_forgot_password_flow(client: AsyncClient):
    res = await client.post("/api/v1/auth/forgot-password", json={"email": "admin@netwatch.io"})
    assert res.status_code == 200
    reset_tok = res.json()["data"]["dev_reset_token"]
    assert reset_tok

    reset_res = await client.post(
        "/api/v1/auth/reset-password",
        json={"token": reset_tok, "new_password": "NetWatch@2026"},
    )
    assert reset_res.status_code == 200
