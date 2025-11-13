from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_session
from app.auth import get_current_user
from app.models import User, Service, Indicator
from app.schemas import ServiceCreate, ServiceRead

router = APIRouter()

@router.get("/services", response_model=List[ServiceRead])
async def get_services(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    statement = select(Service).offset(skip).limit(limit)
    result = await session.execute(statement)
    services = result.scalars().all()
    return services

@router.post("/services", response_model=ServiceRead)
async def create_service(
    service: ServiceCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    db_service = Service(**service.dict())
    session.add(db_service)
    await session.commit()
    await session.refresh(db_service)
    return db_service

@router.get("/services/{service_id}", response_model=ServiceRead)
async def get_service(
    service_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    service = await session.get(Service, service_id)
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    return service

@router.get("/services/{service_id}/indicators")
async def get_service_indicators(
    service_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    statement = select(Indicator).where(Indicator.service_id == service_id)
    result = await session.execute(statement)
    indicators = result.scalars().all()
    return indicators
