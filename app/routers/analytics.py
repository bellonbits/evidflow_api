from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select, func
from sqlalchemy.ext.asyncio import AsyncSession
import groq
from app.database import get_session
from app.auth import get_current_user
from app.models import User, Indicator, Feedback, Beneficiary
from app.schemas import AnalyticsRequest, AnalyticsResponse
from app.config import settings

router = APIRouter()
client = groq.Client(api_key=settings.GROQ_API_KEY)

@router.post("/analytics/insights")
async def generate_ai_insights(
    request: AnalyticsRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    try:
        # Get statistics for AI context
        total_beneficiaries_result = await session.execute(select(func.count(Beneficiary.id)))
        total_beneficiaries = total_beneficiaries_result.scalar()
        
        avg_feedback_result = await session.execute(select(func.avg(Feedback.rating)))
        avg_feedback_rating = avg_feedback_result.scalar() or 0
        
        # Get indicator performance
        indicators_result = await session.execute(select(Indicator))
        indicators = indicators_result.scalars().all()
        
        # Generate AI insights using Groq
        prompt = f"""
        As an M&E data analyst, analyze this program data and provide key insights and recommendations:
        
        Program Statistics:
        - Total beneficiaries: {total_beneficiaries}
        - Average feedback rating: {avg_feedback_rating:.2f}/5
        - Number of active indicators: {len(indicators)}
        
        Key Indicators:
        {chr(10).join([f"- {ind.name}: {ind.current_value}/{ind.target_value} {ind.unit}" for ind in indicators])}
        
        Please provide:
        1. 3-5 key insights about program performance
        2. 2-3 recommendations for improvement
        3. 1-2 potential risks to address
        Format the response in clear, actionable points.
        """
        
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are an experienced M&E specialist analyzing humanitarian and development program data. Provide concise, actionable insights."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1024
        )
        
        insights = response.choices[0].message.content.strip().split('\n')
        
        return {
            "success": True,
            "insights": insights,
            "statistics": {
                "total_beneficiaries": total_beneficiaries,
                "average_rating": round(avg_feedback_rating, 2),
                "indicators_tracked": len(indicators)
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating insights: {str(e)}")

@router.get("/analytics/kpis")
async def get_kpi_metrics(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Calculate various KPIs
    total_beneficiaries_result = await session.execute(select(func.count(Beneficiary.id)))
    total_beneficiaries = total_beneficiaries_result.scalar()
    
    total_services_result = await session.execute(select(func.count(Indicator.id)))
    total_services = total_services_result.scalar()
    
    avg_rating_result = await session.execute(select(func.avg(Feedback.rating)))
    avg_rating = avg_rating_result.scalar() or 0
    
    # Indicator performance
    indicators_result = await session.execute(select(Indicator))
    indicators = indicators_result.scalars().all()
    
    indicator_performance = {
        ind.name: {
            "current": ind.current_value,
            "target": ind.target_value,
            "percentage": round((ind.current_value / ind.target_value * 100), 2) if ind.target_value > 0 else 0,
            "unit": ind.unit
        }
        for ind in indicators
    }
    
    return {
        "success": True,
        "data": {
            "total_beneficiaries": total_beneficiaries,
            "total_services": total_services,
            "average_feedback_rating": round(avg_rating, 2),
            "indicator_performance": indicator_performance
        }
    }

@router.get("/analytics/trends")
async def get_historical_trends(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # This would typically query historical data
    # For now, return mock trends
    return {
        "success": True,
        "data": {
            "beneficiary_growth": [100, 150, 200, 250, 300],
            "service_satisfaction": [3.8, 4.0, 4.2, 4.1, 4.3],
            "indicator_progress": [65, 70, 75, 80, 85]
        }
    }
