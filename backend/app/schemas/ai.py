from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class InsightRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": {"period": "week", "focus": "running"}})
    period: Literal["week", "month"] = "week"
    focus: str | None = Field(default=None, min_length=1, max_length=100)


class InsightResponse(BaseModel):
    period: str
    summary: str = ""
    strengths: list[str] = []
    recommendations: list[str] = []
    caveats: list[str] = []
