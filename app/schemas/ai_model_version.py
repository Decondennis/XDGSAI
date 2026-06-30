from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMModel


class AIModelVersionBase(BaseModel):
    model_name: str
    version: str
    accuracy: float | None = None
    training_date: datetime
    parameters: dict | None = None


class AIModelVersionCreate(AIModelVersionBase):
    pass


class AIModelVersionUpdate(BaseModel):
    model_name: str | None = None
    version: str | None = None
    accuracy: float | None = None
    training_date: datetime | None = None
    parameters: dict | None = None


class AIModelVersionRead(ORMModel, AIModelVersionBase):
    id: int
