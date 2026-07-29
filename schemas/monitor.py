from pydantic import BaseModel

class MonitorCreate(BaseModel):
    name : str
    url : str
    method : str
    check_interval : int
    latency_threshold : int
    timeout_seconds : int = 5
    headers: dict | None = None

    query_params: dict | None= None

    request_body: dict | None = None

    timeout: int = 10

    expected_status_code: int = 200

    expected_response: dict | None = None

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
    headers: dict | None = None
    query_params: dict | None = None
    request_body: dict | None = None
    timeout: int = 10
    expected_status_code: int = 200
    expected_response: dict | None = None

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
    headers: dict | None = None
    query_params: dict | None = None
    request_body: dict | None = None
    timeout: int = 10
    expected_status_code: int = 200
    expected_response: dict | None = None