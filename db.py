from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship
from datetime import datetime

DATABASE_URL = "sqlite:///./meeting_agent.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, default="Untitled Meeting")
    created_at = Column(DateTime, default=datetime.utcnow)

    transcript = Column(Text, default="")
    summary = Column(Text, default="")

    tasks = relationship("Task", back_populates="meeting")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"))

    title = Column(String)
    description = Column(Text, default="")
    deliverable = Column(String, default="")

    owner = Column(String, default="Unassigned")
    deadline = Column(String, default="")

    evidence = Column(Text, default="")  # 原句证据 + timestamp

    status = Column(String, default="OPEN")  # OPEN / IN_PROGRESS / DONE / BLOCKED
    jira_key = Column(String, default="")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    meeting = relationship("Meeting", back_populates="tasks")


def init_db():
    Base.metadata.create_all(bind=engine)
