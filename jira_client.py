import requests
from config import JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN, JIRA_PROJECT_KEY


def jira_enabled():
    return all([JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN, JIRA_PROJECT_KEY])


def create_jira_issue(summary: str, description: str):
    if not jira_enabled():
        return ""

    url = f"{JIRA_BASE_URL}/rest/api/3/issue"
    auth = (JIRA_EMAIL, JIRA_API_TOKEN)

    payload = {
        "fields": {
            "project": {"key": JIRA_PROJECT_KEY},
            "summary": summary,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {"type": "paragraph", "content": [{"type": "text", "text": description}]}
                ],
            },
            "issuetype": {"name": "Task"},
        }
    }

    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    r = requests.post(url, json=payload, headers=headers, auth=auth)

    if r.status_code not in (200, 201):
        print("Jira create failed:", r.status_code, r.text)
        return ""

    return r.json().get("key", "")


def get_jira_issue_status(issue_key: str) -> str:
    if not jira_enabled() or not issue_key:
        return ""

    url = f"{JIRA_BASE_URL}/rest/api/3/issue/{issue_key}"
    auth = (JIRA_EMAIL, JIRA_API_TOKEN)
    headers = {"Accept": "application/json"}

    r = requests.get(url, headers=headers, auth=auth)
    if r.status_code != 200:
        print("Jira fetch failed:", r.status_code, r.text)
        return ""

    data = r.json()
    return data["fields"]["status"]["name"]
