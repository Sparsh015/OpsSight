import time
import httpx
from datetime import datetime

from models import CheckResult, MaintenanceWindow, Incident
from services.incident_service import handle_incident
from app.logger import logger


def perform_monitor_check(
    monitor,
    db
):
    logger.info(
        f"Starting check for monitor: {monitor.name}"
    )

    current_time = datetime.now()

    # Check if monitor is under maintenance
    maintenance_window = db.query(MaintenanceWindow).filter(
        MaintenanceWindow.monitor_id == monitor.id,
        MaintenanceWindow.start_time <= current_time,
        MaintenanceWindow.end_time >= current_time
    ).first()

    if maintenance_window:

        logger.info(
            f"Skipping check for {monitor.name} because it is under maintenance."
        )

        # Resolve any active incident
        existing_incident = db.query(Incident).filter(
            Incident.monitor_id == monitor.id,
            Incident.resolved == False
        ).first()

        if existing_incident:
            existing_incident.resolved = True
            existing_incident.resolved_at = current_time
            db.commit()

        return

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

        if (
            monitor.expected_status_code is not None
            and response.status_code != monitor.expected_status_code
        ):
            is_success = False
            error_desc = (
                f"Expected status code {monitor.expected_status_code} "
                f"but received {response.status_code}"
            )

        if (
            monitor.expected_response is not None
            and response_json != monitor.expected_response
        ):
            is_success = False
            error_desc = (
                "Response body does not match the expected response."
            )

        if not response.is_success and error_desc is None:
            error_desc = response.reason_phrase

        check_result = CheckResult(
            monitor_id=monitor.id,
            status_code=response.status_code,
            response_time=response_time,
            is_success=is_success,
            error_desc=error_desc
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

    monitor.last_checked = current_time

    db.commit()
    db.refresh(check_result)

    handle_incident(
        monitor,
        check_result,
        db
    )

    return check_result