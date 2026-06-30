from __future__ import annotations

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Response
from fastapi import status
from sqlalchemy.orm import Session

from app.database.session import get_db_session
from app.schemas.ai_model_version import AIModelVersionCreate
from app.schemas.ai_model_version import AIModelVersionRead
from app.schemas.ai_model_version import AIModelVersionUpdate
from app.services.ai_model_version_service import AIModelVersionService

router = APIRouter(prefix="/ai-model-versions", tags=["ai-model-versions"])


@router.get("", response_model=list[AIModelVersionRead])
def list_ai_model_versions(db: Session = Depends(get_db_session)) -> list[AIModelVersionRead]:
    return AIModelVersionService(db).list()


@router.get("/{model_version_id}", response_model=AIModelVersionRead)
def get_ai_model_version(model_version_id: int, db: Session = Depends(get_db_session)) -> AIModelVersionRead:
    model_version = AIModelVersionService(db).get(model_version_id)
    if model_version is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI model version not found")
    return model_version


@router.post("", response_model=AIModelVersionRead, status_code=status.HTTP_201_CREATED)
def create_ai_model_version(
    payload: AIModelVersionCreate,
    db: Session = Depends(get_db_session),
) -> AIModelVersionRead:
    return AIModelVersionService(db).create(payload)


@router.put("/{model_version_id}", response_model=AIModelVersionRead)
def update_ai_model_version(
    model_version_id: int,
    payload: AIModelVersionUpdate,
    db: Session = Depends(get_db_session),
) -> AIModelVersionRead:
    model_version = AIModelVersionService(db).update(model_version_id, payload)
    if model_version is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI model version not found")
    return model_version


@router.delete("/{model_version_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_ai_model_version(model_version_id: int, db: Session = Depends(get_db_session)) -> Response:
    deleted = AIModelVersionService(db).delete(model_version_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI model version not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
