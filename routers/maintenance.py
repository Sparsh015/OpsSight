from fastapi import APIRouter, Depends, HTTPException
from typing import List
from app.database import get_db
from auth.token import get_current_user

from models import maintenance_window
from models.monitor import Monitor
from models.maintenance_window import MaintenanceWindow

from schemas.maintenance import (
    MaintenanceWindowCreate,
    MaintenanceResponse,
    MaintenanceWindowUpdate
)

router = APIRouter()


@router.post(
    "/monitors/{monitor_id}/maintenance",
    response_model=MaintenanceResponse
)
def create_maintenance_window(
    monitor_id: int,
    maintenance_window: MaintenanceWindowCreate,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Check if monitor exists and belongs to the current user
    monitor = db.query(Monitor).filter(
        Monitor.id == monitor_id,
        Monitor.user_id == current_user.id
    ).first()

    if not monitor:
        raise HTTPException(
            status_code=404,
            detail="Monitor not found."
        )

    # Validate time range
    if maintenance_window.start_time >= maintenance_window.end_time:
        raise HTTPException(
            status_code=400,
            detail="Start time must be before end time."
        )

    # Check for overlapping maintenance windows
    existing_window = db.query(MaintenanceWindow).filter(
        MaintenanceWindow.monitor_id == monitor_id,
        MaintenanceWindow.start_time < maintenance_window.end_time,
        MaintenanceWindow.end_time > maintenance_window.start_time
    ).first()

    if existing_window:
        raise HTTPException(
            status_code=400,
            detail="Maintenance window overlaps with an existing maintenance window."
        )

    # Create maintenance window
    new_maintenance_window = MaintenanceWindow(
        monitor_id=monitor_id,
        start_time=maintenance_window.start_time,
        end_time=maintenance_window.end_time,
        reason=maintenance_window.reason
    )

    db.add(new_maintenance_window)
    db.commit()
    db.refresh(new_maintenance_window)

    return new_maintenance_window


@router.get("/monitors/{monitor_id}/maintenance", response_model=List[MaintenanceResponse])
def get_maintenance_windows(
    monitor_id: int,
    db = Depends(get_db),
    current_user = Depends(get_current_user)
    ):
    monitor = db.query(Monitor).filter(
        Monitor.id == monitor_id,
        Monitor.user_id == current_user.id
    ).first()

    if not monitor:
        raise HTTPException(
            status_code=404,
            detail = "Monitor not found."
        )
    
    maintenance_windows = db.query(MaintenanceWindow).filter(
        MaintenanceWindow.monitor_id == monitor_id
    ).all()

    return maintenance_windows


@router.put(
    "/maintenance/{maintenance_window_id}",
    response_model=MaintenanceResponse
)
def update_maintenance_window(
    maintenance_window_id: int,
    maintenance_update: MaintenanceWindowUpdate,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Find maintenance window
    maintenance = db.query(MaintenanceWindow).filter(
        MaintenanceWindow.id == maintenance_window_id
    ).first()

    if not maintenance:
        raise HTTPException(
            status_code=404,
            detail="Maintenance window not found."
        )

    # Check ownership
    monitor = db.query(Monitor).filter(
        Monitor.id == maintenance.monitor_id,
        Monitor.user_id == current_user.id
    ).first()

    if not monitor:
        raise HTTPException(
            status_code=404,
            detail="Maintenance window not found."
        )

    # Partial update
    if maintenance_update.start_time is not None:
        maintenance.start_time = maintenance_update.start_time

    if maintenance_update.end_time is not None:
        maintenance.end_time = maintenance_update.end_time

    if maintenance_update.reason is not None:
        maintenance.reason = maintenance_update.reason

    # Validate time range
    if maintenance.start_time >= maintenance.end_time:
        raise HTTPException(
            status_code=400,
            detail="Start time must be before end time."
        )

    # Check overlapping maintenance windows
    existing_window = db.query(MaintenanceWindow).filter(
        MaintenanceWindow.monitor_id == maintenance.monitor_id,
        MaintenanceWindow.id != maintenance.id,
        MaintenanceWindow.start_time < maintenance.end_time,
        MaintenanceWindow.end_time > maintenance.start_time
    ).first()

    if existing_window:
        raise HTTPException(
            status_code=400,
            detail="Maintenance window overlaps with an existing maintenance window."
        )

    db.commit()
    db.refresh(maintenance)

    return maintenance

@router.delete("/maintenance/{maintenance_window_id}")
def delete_maintenance_window(
    maintenance_window_id: int,
    db = Depends(get_db),
    current_user = Depends(get_current_user)
):
    maintenance = db.query(MaintenanceWindow).filter(
        MaintenanceWindow.id == maintenance_window_id
    ).first()
    if not maintenance:
        raise HTTPException(
            status_code=404,
            detail="Maintenance window not found."
        )
    monitor = db.query(Monitor).filter(
        Monitor.id == maintenance.monitor_id,
        Monitor.user_id == current_user.id
    ).first()
    if not monitor:
        raise HTTPException(
            status_code=404,
            detail="Maintenance window not found."
        )
    db.delete(maintenance)
    db.commit()
    return {
        "message": "Maintenance window deleted successfully."
    }