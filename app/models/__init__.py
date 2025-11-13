from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    MEAL_OFFICER = "meal_officer"
    DONOR_VIEW = "donor_view"

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    role: UserRole = Field(default=UserRole.MEAL_OFFICER)
    full_name: str
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Beneficiary(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    contact_info: str
    age: Optional[int] = None
    gender: Optional[str] = None
    location: Optional[str] = None
    demographics: Optional[str] = None  # JSON string for additional data
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    feedback: List["Feedback"] = Relationship(back_populates="beneficiary")
    services: List["BeneficiaryService"] = Relationship(back_populates="beneficiary")

class Service(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    type: str
    description: Optional[str] = None
    target_beneficiaries: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    indicators: List["Indicator"] = Relationship(back_populates="service")
    beneficiaries: List["BeneficiaryService"] = Relationship(back_populates="service")

class Indicator(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    target_value: float
    current_value: float = Field(default=0.0)
    unit: str
    service_id: int = Field(foreign_key="service.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    service: Service = Relationship(back_populates="indicators")

class Feedback(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    beneficiary_id: int = Field(foreign_key="beneficiary.id")
    rating: int = Field(ge=1, le=5)  # 1-5 scale
    comments: Optional[str] = None
    category: str  # CFRM, general, etc.
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    beneficiary: Beneficiary = Relationship(back_populates="feedback")

class Report(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    type: str  # donor, internal, impact_story, etc.
    content: str
    generated_by: int = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

class BeneficiaryService(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    beneficiary_id: int = Field(foreign_key="beneficiary.id")
    service_id: int = Field(foreign_key="service.id")
    enrollment_date: datetime = Field(default_factory=datetime.utcnow)
    status: str = Field(default="active")
    
    # Relationships
    beneficiary: Beneficiary = Relationship(back_populates="services")
    service: Service = Relationship(back_populates="beneficiaries")