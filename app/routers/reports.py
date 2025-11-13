from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from app.database import get_session
from app.auth import get_current_user
from app.models import User, Report
from app.schemas import ReportGenerate, ReportRead

router = APIRouter()

@router.post("/reports/generate", response_model=ReportRead)
async def generate_report(
    report_data: ReportGenerate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Generate report content based on type and parameters
    if report_data.type == "donor":
        content = generate_donor_report(report_data.parameters)
    elif report_data.type == "impact_story":
        content = generate_impact_story(report_data.parameters)
    else:
        content = generate_internal_report(report_data.parameters)
    
    report = Report(
        title=report_data.title,
        type=report_data.type,
        content=content,
        generated_by=current_user.id
    )
    
    session.add(report)
    await session.commit()
    await session.refresh(report)
    return report

@router.get("/reports", response_model=list[ReportRead])
async def list_reports(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    statement = select(Report).offset(skip).limit(limit)
    result = await session.execute(statement)
    reports = result.scalars().all()
    return reports

def generate_donor_report(parameters: dict) -> str:
    return f"""
    DONOR REPORT
    Generated: {datetime.utcnow().strftime('%Y-%m-%d')}
    
    Executive Summary:
    - Total beneficiaries served: {parameters.get('total_beneficiaries', 'N/A')}
    - Key achievements and impact metrics
    - Success stories and testimonials
    
    Financial Summary:
    - Budget utilization
    - Cost per beneficiary
    - Future funding needs
    """

def generate_impact_story(parameters: dict) -> str:
    return f"""
    IMPACT STORY
    {parameters.get('story_title', 'Transforming Lives Through Our Services')}
    
    This story highlights the profound impact of our programs on individual beneficiaries
    and communities. Through qualitative data and personal narratives, we demonstrate
    the real-world change enabled by our interventions.
    """

def generate_internal_report(parameters: dict) -> str:
    return f"""
    INTERNAL M&E REPORT
    Period: {parameters.get('period', 'Q1 2024')}
    
    Performance Metrics:
    - Indicator performance against targets
    - Feedback analysis and trends
    - Operational challenges and solutions
    - Recommendations for improvement
    """
