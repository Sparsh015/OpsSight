from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class MaintenanceWindowCreate(BaseModel):
    start_time: datetime
    end_time: datetime
    reason: Optional[str] = None


class MaintenanceWindowUpdate(BaseModel):
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    reason: Optional[str] = None


class MaintenanceResponse(BaseModel):
    id: int
    monitor_id: int
    start_time: datetime
    end_time: datetime
    reason: Optional[str] = None
    created_at: datetime

    model_config = {
        "from_attributes": True
    }