from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.referral import AnalysisResponse
from app.repositories.tables import CaseRecord, ChunkRecord
from app.services.referral_orchestrator import ReferralOrchestrator

router = APIRouter(prefix="/cases/{case_id}", tags=["analysis"])


@router.post("/analyse", response_model=AnalysisResponse)
async def analyse_case(case_id: str, db: Session = Depends(get_db)) -> AnalysisResponse:
    if not db.get(CaseRecord, case_id):
        raise HTTPException(status_code=404, detail="Case not found")
    if db.query(ChunkRecord).filter(ChunkRecord.case_id == case_id).count() == 0:
        raise HTTPException(status_code=400, detail="No documents have been uploaded")
    return await ReferralOrchestrator(db).analyse(case_id)


@router.get("/analysis", response_model=AnalysisResponse)
def get_analysis(case_id: str, db: Session = Depends(get_db)) -> AnalysisResponse:
    response = ReferralOrchestrator(db).latest_analysis(case_id)
    if not response:
        raise HTTPException(status_code=404, detail="No analysis found")
    return response
