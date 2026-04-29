import os
import json
from datetime import datetime

from fastapi import FastAPI, UploadFile, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from openai import OpenAI

from db import init_db, SessionLocal, Meeting, Task
from llm import generate_summary, extract_tasks, generate_clarify_questions, parse_clarify_answer
from jira_client import create_jira_issue
from scheduler import start_scheduler
from utils import normalize_deadline
from config import OPENAI_API_KEY


app = FastAPI()
templates = Jinja2Templates(directory="templates")

init_db()
start_scheduler()

client = OpenAI(api_key=OPENAI_API_KEY)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def transcribe_audio(filepath: str) -> str:
    with open(filepath, "rb") as f:
        result = client.audio.transcriptions.create(model="whisper-1", file=f)
    return result.text


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    db = SessionLocal()
    meetings = db.query(Meeting).order_by(Meeting.id.desc()).all()
    db.close()
    return templates.TemplateResponse("index.html", {"request": request, "meetings": meetings})


@app.post("/upload")
async def upload_meeting(file: UploadFile, title: str = Form("Untitled Meeting")):
    filepath = os.path.join(UPLOAD_DIR, f"{datetime.utcnow().timestamp()}_{file.filename}")
    with open(filepath, "wb") as f:
        f.write(await file.read())

    transcript = transcribe_audio(filepath)
    summary = generate_summary(transcript)
    extracted_tasks = extract_tasks(transcript)

    db = SessionLocal()
    meeting = Meeting(title=title, transcript=transcript, summary=summary)
    db.add(meeting)
    db.commit()
    db.refresh(meeting)

    for t in extracted_tasks:
        task_title = t.get("title", "Untitled Task")
        owner = t.get("owner", "Unassigned") or "Unassigned"
        deadline = normalize_deadline(t.get("deadline", ""))
        deliverable = t.get("deliverable", "")
        description = t.get("description", "")
        evidence = t.get("evidence", "")

        jira_key = create_jira_issue(task_title, description)

        task = Task(
            meeting_id=meeting.id,
            title=task_title,
            owner=owner,
            deadline=deadline,
            deliverable=deliverable,
            description=description,
            evidence=evidence,
            status="OPEN",
            jira_key=jira_key,
        )
        db.add(task)

    db.commit()
    db.close()

    questions = generate_clarify_questions(extracted_tasks)
    if questions:
        # 将 questions 存到文件中，确保可追溯
        qfile = os.path.join(UPLOAD_DIR, f"clarify_{meeting.id}.json")
        with open(qfile, "w", encoding="utf-8") as f:
            json.dump(questions, f, ensure_ascii=False, indent=2)

        return RedirectResponse(url=f"/clarify/{meeting.id}", status_code=302)

    return RedirectResponse(url=f"/meeting/{meeting.id}", status_code=302)


@app.get("/clarify/{meeting_id}", response_class=HTMLResponse)
def clarify_page(meeting_id: int, request: Request):
    qfile = os.path.join(UPLOAD_DIR, f"clarify_{meeting_id}.json")
    questions = []
    if os.path.exists(qfile):
        with open(qfile, "r", encoding="utf-8") as f:
            questions = json.load(f)

    return templates.TemplateResponse(
        "clarify.html",
        {"request": request, "meeting_id": meeting_id, "questions": questions},
    )


@app.post("/clarify/{meeting_id}")
async def clarify_submit(meeting_id: int, request: Request):
    form = await request.form()

    qfile = os.path.join(UPLOAD_DIR, f"clarify_{meeting_id}.json")
    if not os.path.exists(qfile):
        return RedirectResponse(url=f"/meeting/{meeting_id}", status_code=302)

    with open(qfile, "r", encoding="utf-8") as f:
        questions = json.load(f)

    db = SessionLocal()
    tasks = db.query(Task).filter(Task.meeting_id == meeting_id).order_by(Task.id.asc()).all()

    for idx, q in enumerate(questions):
        task_index = q.get("task_index")
        field = q.get("field")
        answer = form.get(f"q_{idx}", "").strip()

        if answer and task_index is not None and field:
            if 0 <= task_index < len(tasks):
                task = tasks[task_index]
                parsed_value = parse_clarify_answer(field, answer)

                if field == "owner":
                    task.owner = parsed_value
                elif field == "deadline":
                    task.deadline = normalize_deadline(parsed_value)
                elif field == "deliverable":
                    task.deliverable = parsed_value

                task.updated_at = datetime.utcnow()

    db.commit()
    db.close()

    # 完成后删除问题文件
    os.remove(qfile)

    return RedirectResponse(url=f"/meeting/{meeting_id}", status_code=302)


@app.get("/meeting/{meeting_id}", response_class=HTMLResponse)
def meeting_detail(meeting_id: int, request: Request):
    db = SessionLocal()
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    tasks = db.query(Task).filter(Task.meeting_id == meeting_id).order_by(Task.id.asc()).all()
    db.close()

    return templates.TemplateResponse(
        "meeting.html",
        {"request": request, "meeting": meeting, "tasks": tasks},
    )


@app.get("/task/{task_id}/done")
def mark_done(task_id: int):
    db = SessionLocal()
    task = db.query(Task).filter(Task.id == task_id).first()
    meeting_id = 0
    if task:
        task.status = "DONE"
        task.updated_at = datetime.utcnow()
        meeting_id = task.meeting_id
        db.commit()
    db.close()

    return RedirectResponse(url=f"/meeting/{meeting_id}", status_code=302)


@app.get("/task/{task_id}/edit", response_class=HTMLResponse)
def edit_task_page(task_id: int, request: Request):
    db = SessionLocal()
    task = db.query(Task).filter(Task.id == task_id).first()
    db.close()
    return templates.TemplateResponse("task_edit.html", {"request": request, "task": task})


@app.post("/task/{task_id}/edit")
async def edit_task_submit(task_id: int, request: Request):
    form = await request.form()

    db = SessionLocal()
    task = db.query(Task).filter(Task.id == task_id).first()
    meeting_id = 0

    if task:
        task.title = form.get("title", task.title)
        task.owner = form.get("owner", task.owner)
        task.deadline = normalize_deadline(form.get("deadline", task.deadline))
        task.deliverable = form.get("deliverable", task.deliverable)
        task.status = form.get("status", task.status)
        task.description = form.get("description", task.description)
        task.updated_at = datetime.utcnow()
        meeting_id = task.meeting_id

        db.commit()

    db.close()
    return RedirectResponse(url=f"/meeting/{meeting_id}", status_code=302)
