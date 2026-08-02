from fastapi import APIRouter, HTTPException, Depends
from models import CheckResult, User, Monitor, Incident
from app.database import SessionLocal
from app.database import get_db
from schemas.status import StatusPage


router = APIRouter()

@router.get("/status/{status_slug}", response_model=StatusPage)
def status(status_slug : str,
    db = Depends(get_db)):

    company = db.query(User).filter(
        User.status_slug == status_slug,
        User.public_status_enabled == True
    ).first()
    
    if not company:
        raise HTTPException(
            status_code= 404,
            detail = "Status page not found"
        )
    
    monitors = db.query(Monitor).filter(
        Monitor.user_id == company.id
    ).all()

    overall_status = "Operational"
    status_data = []
    has_up_or_down = False
    for monitor in monitors:
        latest_check = db.query(CheckResult).filter(
            CheckResult.monitor_id == monitor.id
        ).order_by(
            CheckResult.checked_at.desc()
        ).first()

        if latest_check:
            status = "UP" if latest_check.is_success else "DOWN"
        else:
            status = "UNKNOWN"
        
        if status != "UNKNOWN":
            has_up_or_down =  True
        
        if status == "DOWN":
            overall_status = "Degraded"

        total_checks = db.query(CheckResult).filter(
            CheckResult.monitor_id == monitor.id,
        ).count()

        successful_checks = db.query(CheckResult).filter(
            CheckResult.monitor_id == monitor.id,
            CheckResult.is_success == True
        ).count()

        if total_checks > 0:
            uptime = (successful_checks / total_checks) * 100
        else:
            uptime = None

        status_data.append(
            {
                "name" : monitor.name,
                "status" : status,
                "uptime" : uptime
            }
        )
    if not has_up_or_down:
        overall_status = "Unknown"

    recent_incidents = db.query(Incident).join(Monitor).filter(
        Monitor.user_id == company.id
    ).order_by(
        Incident.created_at.desc()
    ).limit(10).all()

    incident_data = []

    for incident in recent_incidents:
        incident_data.append(
            {
                "monitor_name": incident.monitor.name,
                "message": incident.message,
                "severity": incident.severity,
                "created_at": incident.created_at
            }
    )
    return {
        "company": company.username,
        "overall_status" : overall_status,
        "monitors": status_data,
        "recent_incidents": incident_data
    }

