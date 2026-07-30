import time
import httpx
from datetime import datetime

from models import CheckResult
from services.incident_service import handle_incident
from app.logger import logger


def perform_monitor_check(
    monitor,
    db
):
    logger.info(
        f"Starting check for monitor: {monitor.name}"
    )

    try:
        start_time = time.time()

        response = httpx.request(
            method=monitor.method,
            url=monitor.url,
            headers=monitor.headers,
            params=monitor.query_params,
            json=monitor.request_body,
            timeout=monitor.timeout_seconds,
            follow_redirects=True
        )

        response_json = None

        try:
            response_json = response.json()
        except Exception:
            pass

        end_time = time.time()

        response_time = int(
            (end_time - start_time) * 1000
        )


        logger.info(
            f"{monitor.name} returned {response.status_code} "
            f"in {response_time} ms"
        )

        is_success = response.is_success
        error_desc = None
        if(monitor.expected_status_code is not None and response.status_code != monitor.expected_status_code):
            
            is_success = False
            error_desc = (
                f"expected status code {monitor.expected_status_code}"
                 f"but received {response.status_code}"
            )
            
        if (monitor.expected_response is not None
    and response_json != monitor.expected_response
):
            is_success = False
            error_desc = "Response body does not match the expected response."
        
        if not response.is_success and error_desc is None:
            error_desc = response.reason_phrase
        
        check_result = CheckResult(
            monitor_id=monitor.id,
            status_code=response.status_code,
            response_time=response_time,
            is_success=is_success,
            error_desc= error_desc
        )

    except Exception as e:

        logger.error(
            f"{monitor.name} check failed: {str(e)}"
        )
        check_result = CheckResult(
            monitor_id=monitor.id,
            status_code=None,
            response_time=None,
            is_success=False,
            error_desc=str(e)
        )

    db.add(check_result)

    monitor.last_checked = datetime.now()
    db.commit()
    db.refresh(check_result)

    handle_incident(
        monitor,
        check_result,
        db
    )
    return check_result