from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.database import get_session
from app.auth import get_current_user
from app.models import Beneficiary, User, Feedback
from app.schemas import BeneficiaryCreate, BeneficiaryRead

router = APIRouter()

@router.get("/beneficiaries", response_model=List[BeneficiaryRead])
async def get_beneficiaries(
    skip: int = 0,
    limit: int = 100,
    location: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    statement = select(Beneficiary)
    if location:
        statement = statement.where(Beneficiary.location == location)
    statement = statement.offset(skip).limit(limit)
    
    result = await session.execute(statement)
    beneficiaries = result.scalars().all()
    return beneficiaries

@router.post("/beneficiaries", response_model=BeneficiaryRead)
async def create_beneficiary(
    beneficiary: BeneficiaryCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    db_beneficiary = Beneficiary(**beneficiary.dict())
    session.add(db_beneficiary)
    await session.commit()
    await session.refresh(db_beneficiary)
    return db_beneficiary

@router.get("/beneficiaries/{beneficiary_id}", response_model=BeneficiaryRead)
async def get_beneficiary(
    beneficiary_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    beneficiary = await session.get(Beneficiary, beneficiary_id)
    if not beneficiary:
        raise HTTPException(status_code=404, detail="Beneficiary not found")
    return beneficiary

@router.get("/beneficiaries/{beneficiary_id}/feedback")
async def get_beneficiary_feedback(
    beneficiary_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    statement = select(Feedback).where(Feedback.beneficiary_id == beneficiary_id)
    result = await session.execute(statement)
    feedback = result.scalars().all()
    return feedback
