"""Initial NetWatch schema and TimescaleDB hypertables

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-26
"""
from alembic import op
from app.database.base import Base
import app.models  # noqa: F401

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)

    if bind.dialect.name == "postgresql":
        op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb;")
        for table in ("device_metrics", "interface_metrics", "connectivity_checks", "device_logs"):
            op.execute(f"SELECT create_hypertable('{table}', 'time', if_not_exists => TRUE);")
            op.execute(
                f"SELECT add_retention_policy('{table}', INTERVAL '90 days', if_not_exists => TRUE);"
            )


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
