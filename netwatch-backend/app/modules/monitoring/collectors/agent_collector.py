import psutil


def collect_local_agent_metrics() -> dict:
    """Collect real host resource metrics using psutil for local/agent-monitored servers."""
    cpu = psutil.cpu_percent(interval=0.1)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent
    return {
        "cpu_percent": round(float(cpu), 1),
        "memory_percent": round(float(mem), 1),
        "disk_percent": round(float(disk), 1),
    }
