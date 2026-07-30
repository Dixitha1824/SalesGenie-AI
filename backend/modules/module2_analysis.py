from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

from services.gemini_service import ask_gemini_json
from database.connection import get_db
from database.models import Lead, LeadScore


router = APIRouter(
    prefix="/scoring",
    tags=["Lead Scoring"]
)


# ============================================================
# Pydantic Models
# ============================================================

class LeadScoreResponse(BaseModel):
    id: int
    lead_id: int
    qualification_score: int
    conversion_probability: float
    engagement_level: str
    recommendation: str
    next_best_action: str
    scoring_model: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LeadScoreUpdateRequest(BaseModel):
    qualification_score: Optional[int] = Field(
        default=None,
        ge=0,
        le=100
    )

    conversion_probability: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0
    )

    engagement_level: Optional[str] = None
    recommendation: Optional[str] = None
    next_best_action: Optional[str] = None


# ============================================================
# Helper Functions
# ============================================================

def _safe_int(value, default=50):
    """
    Convert AI score to an integer between 0 and 100.
    """
    try:
        value = int(float(value))
        return max(0, min(100, value))
    except (TypeError, ValueError):
        return default


def _safe_float(value, default=0.5):
    """
    Convert conversion probability to a float between 0 and 1.
    """
    try:
        value = float(value)
        return max(0.0, min(1.0, value))
    except (TypeError, ValueError):
        return default


def _safe_engagement(value):
    """
    Make sure engagement level is one of the allowed values.
    """
    if not value:
        return "Medium"

    value = str(value).strip().capitalize()

    if value not in ["High", "Medium", "Low"]:
        return "Medium"

    return value


# ============================================================
# 1. Generate AI Lead Score
# POST /scoring/generate/{lead_id}
# ============================================================

@router.post(
    "/generate/{lead_id}",
    response_model=LeadScoreResponse
)
def generate_lead_score(
    lead_id: int,
    db: Session = Depends(get_db)
):

    # --------------------------------------------------------
    # Get Lead
    # --------------------------------------------------------

    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id)
        .first()
    )

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )


    # --------------------------------------------------------
    # Create Detailed AI Prompt
    # --------------------------------------------------------

    prompt = f"""
You are an expert B2B Sales Qualification AI.

Your task is to analyze a sales lead using ALL the information provided.

Do NOT give a generic or fixed score.

The qualification score and conversion probability must be based
on the actual lead information.

Consider the following factors:

1. Company and industry relevance
2. Job title and decision-making authority
3. Company size
4. Budget availability and budget amount
5. Purchase timeline
6. Existing CRM usage
7. Pain points
8. Business goals
9. Lead source
10. Engagement indicators
11. Sales status
12. Notes and additional context

IMPORTANT SCORING GUIDELINES:

qualification_score:
- Integer from 0 to 100.
- A higher score means the lead is more qualified for sales.
- Do NOT always return common values like 65, 75, 85, or 90.
- Use the actual lead information to calculate a realistic score.
- Leads with strong budget, urgent timeline, clear pain points,
  strong business goals, senior decision-makers and good company fit
  should score higher.
- Leads with missing information, weak intent, no budget,
  long purchase timelines or low decision authority should score lower.

conversion_probability:
- Decimal between 0.0 and 1.0.
- Estimate the realistic probability that this lead will convert.
- This should NOT simply be qualification_score / 100.
- Consider purchase timeline, budget, pain points, business goals,
  CRM situation, lead source and engagement.

engagement_level:
- Must be exactly one of:
  High
  Medium
  Low

recommendation:
- Maximum 2 sentences.
- Give a practical sales recommendation based on this specific lead.

next_best_action:
- Maximum 1 sentence.
- Give the most useful immediate action the sales team should take.

Return ONLY valid JSON.

LEAD INFORMATION:

Name:
{lead.name or "Not provided"}

Company:
{lead.company or "Not provided"}

Industry:
{lead.industry or "Not provided"}

Location:
{lead.location or "Not provided"}

Company Size:
{lead.company_size or "Not provided"}

Job Title:
{lead.job_title or "Not provided"}

Email:
{lead.email or "Not provided"}

Phone:
{lead.phone or "Not provided"}

Budget Currency:
{lead.budget_currency or "Not provided"}

Budget Amount:
{lead.budget_amount or "Not provided"}

Lead Source:
{lead.lead_source or "Not provided"}

Purchase Timeline:
{lead.purchase_timeline or "Not provided"}

Current CRM:
{lead.current_crm or "Not provided"}

Pain Points:
{lead.pain_points or "Not provided"}

Business Goals:
{lead.business_goals or "Not provided"}

Current Sales Status:
{lead.status or "New"}

Notes:
{lead.notes or "Not provided"}


Return JSON in exactly this structure:

{{
    "qualification_score": 0,
    "conversion_probability": 0.0,
    "engagement_level": "Medium",
    "recommendation": "",
    "next_best_action": ""
}}
"""


    # --------------------------------------------------------
    # Call Gemini
    # --------------------------------------------------------

    try:
        result = ask_gemini_json(prompt)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI scoring failed: {str(e)}"
        )


    # --------------------------------------------------------
    # Validate AI Result
    # --------------------------------------------------------

    qualification_score = _safe_int(
        result.get("qualification_score"),
        default=50
    )

    conversion_probability = _safe_float(
        result.get("conversion_probability"),
        default=0.5
    )

    engagement_level = _safe_engagement(
        result.get("engagement_level")
    )

    recommendation = str(
        result.get(
            "recommendation",
            "Review the lead details and follow up based on the lead's current needs."
        )
    ).strip()

    next_best_action = str(
        result.get(
            "next_best_action",
            "Contact the lead and qualify their immediate requirements."
        )
    ).strip()


    # --------------------------------------------------------
    # Save AI Score
    # --------------------------------------------------------

    new_score = LeadScore(
        lead_id=lead.id,
        qualification_score=qualification_score,
        conversion_probability=conversion_probability,
        engagement_level=engagement_level,
        recommendation=recommendation,
        next_best_action=next_best_action,
        scoring_model="Gemini 2.5 Flash"
    )

    db.add(new_score)

    try:
        db.commit()
        db.refresh(new_score)

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to save lead score: {str(e)}"
        )


    return new_score


# ============================================================
# 2. Get All Scores for a Lead
# GET /scoring/{lead_id}
# ============================================================

@router.get(
    "/{lead_id}",
    response_model=list[LeadScoreResponse]
)
def get_lead_scores(
    lead_id: int,
    db: Session = Depends(get_db)
):

    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id)
        .first()
    )

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    scores = (
        db.query(LeadScore)
        .filter(LeadScore.lead_id == lead_id)
        .order_by(LeadScore.created_at.desc())
        .all()
    )

    return scores


# ============================================================
# 3. Update Lead Score
# PUT /scoring/update/{score_id}
# ============================================================

@router.put(
    "/update/{score_id}",
    response_model=LeadScoreResponse
)
def update_lead_score(
    score_id: int,
    request: LeadScoreUpdateRequest,
    db: Session = Depends(get_db)
):

    score = (
        db.query(LeadScore)
        .filter(LeadScore.id == score_id)
        .first()
    )

    if not score:
        raise HTTPException(
            status_code=404,
            detail="LeadScore not found"
        )


    update_data = request.model_dump(
        exclude_unset=True
    )


    for key, value in update_data.items():

        if key == "qualification_score":
            value = _safe_int(value)

        elif key == "conversion_probability":
            value = _safe_float(value)

        elif key == "engagement_level":
            value = _safe_engagement(value)

        setattr(
            score,
            key,
            value
        )


    try:

        db.commit()
        db.refresh(score)

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to update lead score: {str(e)}"
        )


    return score


# ============================================================
# 4. Delete Lead Score
# DELETE /scoring/{score_id}
# ============================================================

@router.delete(
    "/{score_id}"
)
def delete_lead_score(
    score_id: int,
    db: Session = Depends(get_db)
):

    score = (
        db.query(LeadScore)
        .filter(LeadScore.id == score_id)
        .first()
    )

    if not score:
        raise HTTPException(
            status_code=404,
            detail="LeadScore not found"
        )


    db.delete(score)

    try:

        db.commit()

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete lead score: {str(e)}"
        )


    return {
        "message": "Lead Score deleted successfully"
    }