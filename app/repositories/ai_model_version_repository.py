from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ai_model_version import AIModelVersion
from app.repositories.base import SQLAlchemyRepository
from app.schemas.ai_model_version import AIModelVersionCreate


class AIModelVersionRepository(SQLAlchemyRepository[AIModelVersion, AIModelVersionCreate]):
    def __init__(self, db: Session) -> None:
        super().__init__(AIModelVersion, db)
