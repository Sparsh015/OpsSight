from apscheduler.schedulers.background import BackgroundScheduler
from datetime import timedelta, datetime

from app.database import SessionLocal
from models import Monitor
from services.monitor_service import perform_monitor_check
from app.logger import logger

scheduler = BackgroundScheduler()


def check_all_monitors():
    logger.info("Running scheduled monitor checks")

    db = SessionLocal()

    try:
        # Fetch only active monitors.
        # Inactive monitors are intentionally skipped.
        monitors = db.query(Monitor).filter(
            Monitor.is_active == True
        ).all()

        # Check every active monitor individually.
        for monitor in monitors:

            # If this monitor has never been checked,
            # perform the first check immediately.
            if monitor.last_checked is None:
                perform_monitor_check(monitor, db)
                continue

            # Calculate when the next check should happen
            # based on the monitor's check interval.
            next_check_time = (
                monitor.last_checked +
                timedelta(seconds=monitor.check_interval)
            )

            # Run the check only if the scheduled interval
            # has elapsed. Otherwise, wait until the next
            # scheduler execution.
            if datetime.now() >= next_check_time:
                perform_monitor_check(monitor, db)

    finally:
        # Always close the database session,
        # even if an exception occurs.
        db.close()


scheduler.add_job(
    check_all_monitors,
    "interval",
    seconds=10,
    max_instances=3
)