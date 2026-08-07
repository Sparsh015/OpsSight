from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class StatusMonitor(BaseModel):
    name : str
    status : str
    uptime : Optional[float] = None


class StatusPage(BaseModel):
    company: str
    overall_status: str
    monitors: list[StatusMonitor]

class IncidentResponse(BaseModel):
    monitor_name: str
    message: str
    severity: str
    created_at: datetime