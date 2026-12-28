import math
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class ScoreBreakdown(BaseModel):
    H: float = Field(ge=0, le=100)
    R: float = Field(ge=0, le=100)
    T: float = Field(ge=0, le=100)
    P: float = Field(ge=0, le=100)

    @model_validator(mode="after")
    def validate_sale_penalty(self):
        if self.P not in {0, 5, 20}:
            raise ValueError("p must be 0, 5, or 20,")

        return self


class ScoreResult(BaseModel):
    score: float = Field(ge=0, le=100)
    decision: Literal["BUY","WAIT"]
    score_breakdown: ScoreBreakdown

def calculate_recommendation_score(score_breakdown: ScoreBreakdown,) -> ScoreResult:
    """
    Calculate the deterministic But/Wait score.
    
    B = (0.70 * H) - (0.15 * R) + (0.15 * T)
    final score = clamp(B - P, 0, 100)
    """

    values = (
        score_breakdown.H,
        score_breakdown.R,
        score_breakdown.T,
        score_breakdown.P,
    )

    if not all (math.isfinite(value) for value in values):
        raise ValueError("Score components must be finite numbers")

    base_score = ((0.70 * score_breakdown.H) - (0.15 * score_breakdown.R) + (0.15 * score_breakdown.P))

    final_score = max(0, min(100, base_score - score_breakdown.P))
    final_score = round(final_score, 2)

    return ScoreResult(
        score = final_score,
        decision="BUT" if final_score >= 60 else "WAIT",
        score_breakdown=score_breakdown,
    )