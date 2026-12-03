from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class InsightRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": {"period": "week", "focus": "running", "refresh": False}})
    period: Literal["week", "month"] = "week"
    focus: str | None = Field(default=None, min_length=1, max_length=100)
    refresh: bool = False
    model: str | None = Field(default=None, min_length=1, max_length=100, pattern=r"^[A-Za-z0-9._:/-]+$")


class InsightResponse(BaseModel):
    period: str
    summary: str = ""
    strengths: list[str] = []
    recommendations: list[str] = []
    caveats: list[str] = []
    cached: bool = False
    generated_at: datetime | None = None


class ModelList(BaseModel):
    provider: str
    default_model: str | None
    models: list[str]
