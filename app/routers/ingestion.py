from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
import pandas as pd
import io
import json
from app.database import get_session
from app.auth import get_current_user
from app.models import User, Beneficiary, Feedback
from app.schemas import BeneficiaryCreate
from app.services.kobo_service import kobo_service

router = APIRouter()

@router.post("/ingest/kobo")
async def ingest_kobo_data(
    form_id: str = Query(..., description="Kobo form ID"),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    try:
        submissions = await kobo_service.fetch_submissions(form_id)
        
        records_processed = 0
        for submission in submissions.get('results', []):
            # Map Kobo submission to beneficiary data
            beneficiary_data = BeneficiaryCreate(
                name=submission.get('name', ''),
                contact_info=submission.get('contact_info', ''),
                age=submission.get('age'),
                gender=submission.get('gender'),
                location=submission.get('location'),
                demographics=json.dumps(submission)
            )
            
            beneficiary = Beneficiary(**beneficiary_data.dict())
            session.add(beneficiary)
            records_processed += 1
        
        await session.commit()
        return {
            "success": True,
            "message": f"Successfully processed {records_processed} records from Kobo",
            "records_processed": records_processed
        }
    
    except Exception as e:
        await session.rollback()
        raise HTTPException(500, f"Error processing Kobo data: {str(e)}")

@router.get("/ingest/kobo/forms")
async def get_kobo_forms(
    current_user: User = Depends(get_current_user)
):
    try:
        forms = await kobo_service.get_forms()
        return {
            "success": True,
            "data": forms.get('results', [])
        }
    except Exception as e:
        raise HTTPException(500, f"Error fetching Kobo forms: {str(e)}")

@router.post("/ingest/excel")
async def ingest_excel_data(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(400, "Only Excel files are supported")
    
    try:
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))
        
        records_processed = 0
        for _, row in df.iterrows():
            beneficiary_data = BeneficiaryCreate(
                name=row.get('name', ''),
                contact_info=row.get('contact_info', ''),
                age=row.get('age'),
                gender=row.get('gender'),
                location=row.get('location'),
                demographics=row.get('demographics')
            )
            
            beneficiary = Beneficiary(**beneficiary_data.dict())
            session.add(beneficiary)
            records_processed += 1
        
        await session.commit()
        return {
            "success": True,
            "message": f"Successfully processed {records_processed} records",
            "records_processed": records_processed
        }
    
    except Exception as e:
        await session.rollback()
        raise HTTPException(500, f"Error processing file: {str(e)}")

@router.post("/ingest/feedback")
async def ingest_feedback_data(
    beneficiary_id: int,
    rating: int,
    comments: str = None,
    category: str = "general",
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    feedback = Feedback(
        beneficiary_id=beneficiary_id,
        rating=rating,
        comments=comments,
        category=category
    )
    
    session.add(feedback)
    await session.commit()
    await session.refresh(feedback)
    
    return {
        "success": True,
        "message": "Feedback submitted successfully", 
        "feedback_id": feedback.id
    }
