from typing_extensions import Optional
from pydantic import BaseModel

class MonitorCreate(BaseModel):
    name : str
    url : str
    method : str
    check_interval : int
    latency_threshold : int
    timeout_seconds : int = 5
    headers: Optional[dict] = None

    query_params: Optional[dict] = None

    request_body: Optional[dict] = None

    timeout: int = 10

    expected_status_code: int = 200

    expected_response: Optional[dict] = None

class MonitorResponse(BaseModel):
    id: int
    user_id: int
    name: str
    url: str
    method: str
    check_interval: int
    latency_threshold: int
    timeout_seconds: int
    is_active: bool
    headers: Optional[dict] = None
    query_params: Optional[dict] = None
    request_body: Optional[dict] = None
    timeout: int = 10
    expected_status_code: int = 200
    expected_response: Optional[dict] = None

    class Config: 
        from_attributes = True

class MonitorUpdate(BaseModel):
    name: str
    url : str
    method: str
    check_interval: int
    latency_threshold: int
    timeout_seconds: int
    is_active: bool
    headers: Optional[dict] = None
    query_params: Optional[dict] = None
    request_body: Optional[dict] = None
    timeout: int = 10
    expected_status_code: int = 200
    expected_response: Optional[dict] = None