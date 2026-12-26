import jwt
import socketio
from app.core.security import decode_token

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins="*",
    logger=False,
    engineio_logger=False,
)


@sio.event
async def connect(sid, environ, auth):
    token = None
    if isinstance(auth, dict):
        token = auth.get("token")
    if not token:
        return False
    try:
        payload = decode_token(token)
        org_id = payload.get("org_id")
        user_id = payload.get("sub")
        await sio.save_session(sid, {"user_id": user_id, "org_id": org_id})
        if org_id:
            await sio.enter_room(sid, f"org:{org_id}")
        else:
            await sio.enter_room(sid, "global")
    except jwt.PyJWTError:
        return False


@sio.event
async def disconnect(sid):
    pass


async def emit_org_event(org_id: str, event: str, data: dict) -> None:
    """Emit a real-time event scoped to an organization room and global admins."""
    await sio.emit(event, data, room=f"org:{org_id}")
    await sio.emit(event, data, room="global")
