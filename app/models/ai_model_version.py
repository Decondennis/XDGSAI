from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime
from sqlalchemy import JSON
from sqlalchemy import Numeric
from sqlalchemy import String
from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from app.database.base import Base


class AIModelVersion(Base):
    __tablename__ = "ai_model_versions"
    __table_args__ = (UniqueConstraint("model_name", "version", name="uq_ai_model_versions_model_version"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    model_name: Mapped[str] = mapped_column(String(100))
    version: Mapped[str] = mapped_column(String(50))
    accuracy: Mapped[float | None] = mapped_column(Numeric(10, 4), nullable=True)
    training_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    parameters: Mapped[dict | None] = mapped_column(JSON, nullable=True)
