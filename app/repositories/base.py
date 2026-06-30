from __future__ import annotations

from collections.abc import Sequence
from typing import Any
from typing import Generic
from typing import TypeVar

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database.base import Base

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)


class SQLAlchemyRepository(Generic[ModelType, CreateSchemaType]):
    def __init__(self, model: type[ModelType], db: Session) -> None:
        self.model = model
        self.db = db

    def list(self) -> Sequence[ModelType]:
        return self.db.query(self.model).order_by(self.model.id).all()

    def get(self, entity_id: int) -> ModelType | None:
        return self.db.get(self.model, entity_id)

    def create(self, payload: CreateSchemaType | dict[str, Any]) -> ModelType:
        data = payload.model_dump() if isinstance(payload, BaseModel) else payload
        entity = self.model(**data)
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def update(self, entity: ModelType, data: dict[str, Any]) -> ModelType:
        for field, value in data.items():
            setattr(entity, field, value)
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def delete(self, entity: ModelType) -> None:
        self.db.delete(entity)
        self.db.commit()
