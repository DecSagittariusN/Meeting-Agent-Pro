from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler

from db import SessionLocal, Task
from notifier import send_feishu, send_email
from jira_client import get_jira_issue_status
from config import REMINDER_DAYS_NO_PROGRESS


def sync_jira_status():
    db = SessionLocal()
    tasks = db.query(Task).filter(Task.jira_key != "").all()

    for t in tasks:
        status = get_jira_issue_status(t.jira_key)
        if status.lower() in ["done", "closed", "resolved"]:
            t.status = "DONE"
            t.updated_at = datetime.utcnow()

    db.commit()
    db.close()


def daily_reminder_job():
    db = SessionLocal()
    tasks = db.query(Task).filter(Task.status != "DONE").all()

    if not tasks:
        db.close()
        return

    lines = ["📌 Meeting Agent 今日待跟进任务（无进展提醒）：\n"]

    now = datetime.utcnow()
    threshold = now - timedelta(days=REMINDER_DAYS_NO_PROGRESS)

    for t in tasks:
        if t.updated_at and t.updated_at < threshold:
            lines.append(
                f"- [{t.id}] {t.title} | Owner:{t.owner} | Deadline:{t.deadline} | Status:{t.status} | Jira:{t.jira_key}"
            )

    if len(lines) == 1:
        db.close()
        return

    msg = "\n".join(lines)
    send_feishu(msg)
    send_email("Meeting Agent - Daily Follow-up Reminder", msg)

    db.close()


def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(sync_jira_status, "interval", hours=6)
    scheduler.add_job(daily_reminder_job, "interval", hours=24)
    scheduler.start()
