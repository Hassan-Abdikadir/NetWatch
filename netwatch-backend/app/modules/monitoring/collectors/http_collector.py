import time
import httpx


async def collect_http(url: str, timeout: float = 5.0) -> dict:
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            resp = await client.get(url)
            latency = round((time.perf_counter() - start) * 1000, 2)
            return {"is_up": resp.status_code < 500, "status_code": resp.status_code, "latency_ms": latency}
    except Exception:
        return {"is_up": False, "status_code": None, "latency_ms": 0.0}
