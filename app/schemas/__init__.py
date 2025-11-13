from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from app.models import UserRole

# Import auth schemas
from .auth import UserLogin, UserCreate, UserRead, Token, TokenData

# Beneficiary Schemas
class BeneficiaryCreate(BaseModel):
    name: str
    contact_info: str
    age: Optional[int] = None
    gender: Optional[str] = None
    location: Optional[str] = None
    demographics: Optional[str] = None

class BeneficiaryRead(BaseModel):
    id: int
    name: str
    contact_info: str
    age: Optional[int]
    gender: Optional[str]
    location: Optional[str]
    demographics: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# Service Schemas
class ServiceCreate(BaseModel):
    name: str
    type: str
    description: Optional[str] = None
    target_beneficiaries: Optional[str] = None

class ServiceRead(BaseModel):
    id: int
    name: str
    type: str
    description: Optional[str]
    target_beneficiaries: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# Analytics Schemas
class AnalyticsRequest(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    service_id: Optional[int] = None
    indicators: Optional[List[str]] = None

class AnalyticsResponse(BaseModel):
    insights: List[str]
    trends: dict
    predictions: Optional[dict] = None
    kpis: dict

# Report Schemas
class ReportGenerate(BaseModel):
    title: str
    type: str
    parameters: dict

class ReportRead(BaseModel):
    id: int
    title: str
    type: str
    content: str
    generated_by: int
    created_at: datetime

    class Config:
        from_attributes = True
