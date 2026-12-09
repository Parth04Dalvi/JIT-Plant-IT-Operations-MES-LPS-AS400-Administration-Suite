from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class AS400UserCreate(BaseModel):
    username: str = Field(..., max_length=10, description="IBM i / AS400 10-character profile ID")
    full_name: str
    department: str
    user_class: str = "*USER"
    ad_group: str


class AS400UserResponse(BaseModel):
    id: int
    username: str
    full_name: str
    department: str
    user_class: str
    ad_group: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class PartSyncRequest(BaseModel):
    part_number: str
    description: str
    production_line: str
    mes_revision: str
    lps_revision: str
    bom_quantity: int = 1


class PartSyncResponse(BaseModel):
    id: int
    part_number: str
    description: str
    production_line: str
    mes_revision: str
    lps_revision: str
    bom_quantity: int
    sync_status: str
    last_synced_at: datetime

    class Config:
        from_attributes = True


class IncidentCreate(BaseModel):
    line_area: str
    shift: str
    severity: str
    category: str
    summary: str
    baseline_triage_mins: float = 45.0


class IncidentResolve(BaseModel):
    actual_triage_mins: float = Field(..., gt=0)


class IncidentResponse(BaseModel):
    id: int
    ticket_code: str
    line_area: str
    shift: str
    severity: str
    category: str
    summary: str
    status: str
    baseline_triage_mins: float
    actual_triage_mins: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True
