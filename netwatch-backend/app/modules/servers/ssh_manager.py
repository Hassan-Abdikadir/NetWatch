from typing import Optional

try:
    import asyncssh
    HAS_ASYNCSSH = True
except ImportError:
    HAS_ASYNCSSH = False


async def run_ssh_diagnostic(
    host: str,
    username: str,
    password: Optional[str] = None,
    command: str = "uptime",
    timeout: int = 5,
) -> dict:
    """Run an authorized read-only diagnostic command on a managed Linux server."""
    if not HAS_ASYNCSSH:
        return {"ok": False, "error": "asyncssh not installed"}
    try:
        async with asyncssh.connect(
            host, username=username, password=password, known_hosts=None, connect_timeout=timeout
        ) as conn:
            result = await conn.run(command, check=False)
            return {"ok": result.exit_status == 0, "stdout": result.stdout, "stderr": result.stderr}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
