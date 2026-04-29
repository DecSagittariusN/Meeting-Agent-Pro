📌 Meeting Agent Pro 项目说明

1️⃣ 项目解决的核心痛点

在真实企业协作中，会议本身并不缺，而是“会议之后发生的事情”严重断裂，本项目主要解决以下四类核心问题：

❌ 痛点 1：会议内容无法结构化沉淀
会议记录依赖人工纪要
信息丢失严重（特别是口头决策）
不同人理解不一致

👉 结果：会议结束 ≠ 信息同步完成

❌ 痛点 2：Action Item（待办）大量丢失
会议中说“你跟一下”
但没有：
明确负责人
明确截止时间
明确交付物

👉 结果：任务进入“黑洞状态”

❌ 痛点 3：执行链条断裂（会议→任务系统割裂）
纪要在文档
任务在 Jira / 飞书 / Trello
人在 Slack / 飞书聊天

👉 结果：信息分散，无法闭环追踪

❌ 痛点 4：缺乏持续跟进机制
没人知道任务是否延期
没人提醒责任人
项目经理靠“人工催”

👉 结果：执行不可控

🎯 本项目目标

把会议从“信息记录工具”升级为“执行驱动系统（Execution System）”

实现：

📌 会议 = 自动生成任务系统入口
📌 任务 = 自动进入执行与追踪闭环
📌 系统 = 自动持续推动执行完成

2️⃣ 核心逻辑流（Agent Workflow）

本系统不是单一模型，而是一个多阶段 Agent 流水线（Agent Pipeline System）

🔷 总体流程图（逻辑链）
会议录音
   ↓
语音转写（Whisper）
   ↓
┌─────────────────────┐
│ 会议理解 Agent       │
│ - 纪要生成           │
│ - 决议提取           │
└─────────────────────┘
   ↓
┌─────────────────────┐
│ 任务抽取 Agent       │
│ - Action Item 提取   │
│ - 结构化任务生成     │
└─────────────────────┘
   ↓
┌─────────────────────┐
│ 校验/补全 Agent      │
│ - 缺失字段检测       │
│ - 澄清问题生成       │
└─────────────────────┘
   ↓
┌─────────────────────┐
│ 执行编排 Agent       │
│ - Jira 创建任务      │
│ - 飞书/邮件同步      │
└─────────────────────┘
   ↓
┌─────────────────────┐
│ 跟踪 Agent           │
│ - Jira 状态同步      │
│ - 超期检测           │
│ - 自动提醒           │
└─────────────────────┘
🧠 是否包含长链推理（Long Chain Reasoning）

✔ 是的，本系统核心依赖长链推理能力（Long Context + Multi-step Reasoning）

具体体现在：

🧩 1. 会议理解（Multi-turn Reasoning）

模型需要从自然语言中推断：

“我们下周上线吧”
→ 推断：存在决议（Decision）
→ 推断：隐含时间（Next Week）
→ 推断：涉及系统上线任务
🧩 2. Action Item 补全推理

例如：

“你来跟一下这个需求”

模型需要推理：

谁是“你”（owner）
“跟一下”具体任务是什么
是否缺 deadline
是否缺 deliverable

👉 这是典型的隐式任务结构恢复（Implicit Task Reconstruction）

🧩 3. 风险识别推理

例如：

“这个依赖供应商，可能会慢一点”

模型推理：

dependency risk
timeline risk
blocker classification
🧩 4. 执行一致性推理（跨系统）

系统需要确保：

会议中的任务
Jira 中的任务
本地数据库任务

三者一致

👉 属于跨系统状态一致性推理（Cross-System State Reasoning）

🤖 是否包含多 Agent 协作（Multi-Agent System）

✔ 是，本系统本质是一个 多 Agent 编排系统（Multi-Agent Orchestration System）

🧠 Agent 分工如下：
① Meeting Understanding Agent

职责：

转写 → 语义理解
生成会议纪要
提取决议
② Task Extraction Agent

职责：

抽取 Action Items
结构化任务（JSON schema）
补全初步字段
③ Clarification Agent

职责：

检测缺失字段
生成澄清问题
提升任务结构完整性
④ Execution Agent

职责：

创建 Jira 任务
推送飞书 / 邮件
绑定任务与会议证据链
⑤ Tracking Agent

职责：

定时拉取 Jira 状态
更新任务状态
识别超期任务
触发提醒
🔁 Multi-Agent 协作特点
✔ 1. 顺序协作（Pipeline Mode）

Agent 按阶段串联执行：

会议 → 理解 → 抽取 → 校验 → 执行 → 跟踪

✔ 2. 状态共享（Shared Memory）

所有 Agent 共享：

meeting transcript
task schema
task state
jira state
✔ 3. 闭环反馈（Closed Loop）

Tracking Agent 会反向影响系统：

Jira Done → DB 更新 DONE
overdue → 自动提醒
long inactive → escalate
✔ 4. 人机协作（Human-in-the-loop）

Clarification Agent 允许：

人类补全任务信息
修正 AI 不确定字段
🚀 总结一句话（产品级定义）

Meeting Agent Pro 是一个基于多 Agent 协作与长链推理的会议执行系统，它将“会议内容”自动转化为“可追踪、可执行、可闭环的任务系统”，并持续驱动执行完成。
