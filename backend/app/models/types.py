"""SHOMEI AI - Cross-Dialect SQLAlchemy Column Types"""

from sqlalchemy import JSON, Uuid
from sqlalchemy.dialects.postgresql import JSONB

# Native UUID on PostgreSQL, portable CHAR(32) on SQLite
GUID = Uuid(as_uuid=True)
# Callable class alias for models written as PG_UUID(as_uuid=True)
UUIDType = Uuid

# Native JSONB on PostgreSQL, portable JSON on SQLite
JSONType = JSON().with_variant(JSONB(), "postgresql")
