import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Jira
JIRA_BASE_URL = os.getenv("JIRA_BASE_URL", "")
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN", "")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "TEST")

# 飞书
FEISHU_WEBHOOK = os.getenv("FEISHU_WEBHOOK", "")

# 邮件提醒（可选）
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
SMTP_TO = os.getenv("SMTP_TO", "")

# Reminder策略
REMINDER_DAYS_NO_PROGRESS = int(os.getenv("REMINDER_DAYS_NO_PROGRESS", "2"))
