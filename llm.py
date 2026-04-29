import json
from openai import OpenAI
from config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

SUMMARY_PROMPT = """
你是一个会议执行官（Meeting Ops Agent）。
请根据会议转写文本生成结构化会议纪要，输出 Markdown。

必须包含：
- 会议主题
- 关键讨论点
- 决议（Decisions）
- Action Items（任务清单）
- 风险/阻塞点（Risks/Blockers）
- 未解决问题（Open Questions）

要求：语言简洁明确，偏项目管理风格。
"""

TASK_EXTRACT_PROMPT = """
你是一个任务抽取 Agent。
请从会议转写中抽取所有 Action Items，并输出严格 JSON。

JSON 格式：
{
  "tasks":[
    {
      "title":"任务标题",
      "owner":"负责人(若没有则 Unassigned)",
      "deadline":"截止日期(若没有则空字符串)",
      "deliverable":"交付物(若没有则空字符串)",
      "description":"任务说明",
      "evidence":"原文证据(包含一句话+时间点)"
    }
  ]
}

只输出 JSON，不要输出其他文字。
"""

CLARIFY_PROMPT = """
你是一个项目经理助手。
下面是会议中抽取的任务列表。请检查每个任务是否缺少字段：
- owner
- deadline
- deliverable

如果缺少，请生成澄清问题。输出严格 JSON：

{
  "questions":[
     {
       "task_index": 0,
       "field": "owner|deadline|deliverable",
       "question": "要问的问题"
     }
  ]
}

规则：
- 如果 owner 是 Unassigned 或空，必须问负责人是谁
- 如果 deadline 为空，必须问截止日期
- 如果 deliverable 为空，必须问交付物是什么
- 问题必须简短清晰
只输出 JSON。
"""

ANSWER_PARSE_PROMPT = """
你是一个信息抽取助手。
用户对澄清问题给出了回答，请将回答解析成标准字段值。

输出严格 JSON：
{
  "value": "解析后的字段值"
}

规则：
- 如果 field 是 deadline，请尽量输出 YYYY-MM-DD 格式
- 如果无法解析，直接返回原回答
只输出 JSON。
"""


def generate_summary(transcript: str) -> str:
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SUMMARY_PROMPT},
            {"role": "user", "content": transcript},
        ],
    )
    return resp.choices[0].message.content


def extract_tasks(transcript: str) -> list:
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": TASK_EXTRACT_PROMPT},
            {"role": "user", "content": transcript},
        ],
    )
    content = resp.choices[0].message.content.strip()
    try:
        return json.loads(content).get("tasks", [])
    except Exception:
        print("Task JSON parse failed:", content)
        return []


def generate_clarify_questions(tasks: list) -> list:
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": CLARIFY_PROMPT},
            {"role": "user", "content": json.dumps({"tasks": tasks}, ensure_ascii=False)},
        ],
    )

    content = resp.choices[0].message.content.strip()
    try:
        return json.loads(content).get("questions", [])
    except Exception:
        print("Clarify JSON parse failed:", content)
        return []


def parse_clarify_answer(field: str, answer: str) -> str:
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": ANSWER_PARSE_PROMPT},
            {"role": "user", "content": json.dumps({"field": field, "answer": answer}, ensure_ascii=False)},
        ],
    )

    content = resp.choices[0].message.content.strip()
    try:
        return json.loads(content).get("value", answer)
    except Exception:
        return answer
