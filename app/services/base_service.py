from __future__ import annotations

from collections.abc import Sequence
from typing import Generic
from typing import TypeVar

from pydantic import BaseModel

from app.database.base import Base
from app.repositories.base import SQLAlchemyRepository

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDService(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, repository: SQLAlchemyRepository[ModelType, CreateSchemaType]) -> None:
        self.repository = repository

    def list(self) -> Sequence[ModelType]:
        return self.repository.list()

    def get(self, entity_id: int) -> ModelType | None:
        return self.repository.get(entity_id)

    def create(self, payload: CreateSchemaType) -> ModelType:
        return self.repository.create(payload)

    def update(self, entity_id: int, payload: UpdateSchemaType) -> ModelType | None:
        entity = self.repository.get(entity_id)
        if entity is None:
            return None
        data = payload.model_dump(exclude_unset=True)
        return self.repository.update(entity, data)

    def delete(self, entity_id: int) -> bool:
        entity = self.repository.get(entity_id)
        if entity is None:
            return False
        self.repository.delete(entity)
        return True
