from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ai_model_version import AIModelVersion
from app.repositories.ai_model_version_repository import AIModelVersionRepository
from app.schemas.ai_model_version import AIModelVersionCreate
from app.schemas.ai_model_version import AIModelVersionUpdate
from app.services.base_service import CRUDService


class AIModelVersionService(CRUDService[AIModelVersion, AIModelVersionCreate, AIModelVersionUpdate]):
    def __init__(self, db: Session) -> None:
        super().__init__(AIModelVersionRepository(db))
