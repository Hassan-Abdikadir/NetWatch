import asyncio
from sqlalchemy import select

from app.database.connection import AsyncSessionLocal
from app.models.device import Device
from app.modules.monitoring.service import poll_device_and_evaluate
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.poll_all_devices")
def poll_all_devices():
    async def _run():
        async with AsyncSessionLocal() as db:
            devices = (await db.execute(select(Device).where(Device.deleted_at.is_(None)))).scalars().all()
            for device in devices:
                await poll_device_and_evaluate(db, device)
            await db.commit()
            return len(devices)

    return asyncio.run(_run())
