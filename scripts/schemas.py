"""15 个 Agent 工具的 JSON Schema 定义（用于数据合成与评测校验）。"""

TOOLS = [
    # --- 日程与效率 (4) ---
    {
        "name": "create_calendar_event",
        "description": "在用户日历中创建一个新的日程事件。",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "日程标题"},
                "start_time": {"type": "string", "description": "开始时间，格式 YYYY-MM-DD HH:MM"},
                "duration_minutes": {"type": "integer", "minimum": 15, "maximum": 480, "description": "持续时长（分钟）"},
                "attendees": {"type": "array", "items": {"type": "string"}, "description": "参会人列表"},
                "location": {"type": "string", "description": "会议地点或线上链接"},
            },
            "required": ["title", "start_time", "duration_minutes"],
            "additionalProperties": False,
        },
    },
    {
        "name": "query_calendar_events",
        "description": "查询指定日期的日历日程列表。",
        "parameters": {
            "type": "object",
            "properties": {
                "date": {"type": "string", "description": "查询日期，格式 YYYY-MM-DD"},
                "keyword": {"type": "string", "description": "可选的标题关键词过滤"},
            },
            "required": ["date"],
            "additionalProperties": False,
        },
    },
    {
        "name": "set_reminder",
        "description": "设置一个定时提醒事项。",
        "parameters": {
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "提醒内容"},
                "remind_at": {"type": "string", "description": "提醒时间，格式 YYYY-MM-DD HH:MM"},
                "repeat": {"type": "string", "enum": ["none", "daily", "weekly"], "description": "重复频率"},
            },
            "required": ["content", "remind_at"],
            "additionalProperties": False,
        },
    },
    {
        "name": "send_email",
        "description": "向指定收件人发送电子邮件。",
        "parameters": {
            "type": "object",
            "properties": {
                "to": {"type": "string", "description": "收件人邮箱地址"},
                "subject": {"type": "string", "description": "邮件主题"},
                "body": {"type": "string", "description": "邮件正文"},
                "cc": {"type": "array", "items": {"type": "string"}, "description": "抄送邮箱列表"},
            },
            "required": ["to", "subject", "body"],
            "additionalProperties": False,
        },
    },
    # --- 查询与生活服务 (4) ---
    {
        "name": "get_weather",
        "description": "查询指定城市的天气预报信息。",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "城市名称"},
                "date": {"type": "string", "description": "查询日期，格式 YYYY-MM-DD"},
                "unit": {"type": "string", "enum": ["celsius", "fahrenheit"], "description": "温度单位"},
            },
            "required": ["city"],
            "additionalProperties": False,
        },
    },
    {
        "name": "search_flights",
        "description": "查询两地之间的航班信息。",
        "parameters": {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "出发城市或机场"},
                "destination": {"type": "string", "description": "到达城市或机场"},
                "departure_date": {"type": "string", "description": "出发日期，格式 YYYY-MM-DD"},
                "cabin_class": {"type": "string", "enum": ["economy", "business", "first"], "description": "舱位等级"},
            },
            "required": ["origin", "destination", "departure_date"],
            "additionalProperties": False,
        },
    },
    {
        "name": "book_hotel",
        "description": "根据入住信息预订酒店房间。",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "入住城市"},
                "check_in": {"type": "string", "description": "入住日期，格式 YYYY-MM-DD"},
                "nights": {"type": "integer", "minimum": 1, "maximum": 30, "description": "入住晚数"},
                "guests": {"type": "integer", "minimum": 1, "maximum": 10, "description": "入住人数"},
                "max_price": {"type": "number", "minimum": 50, "description": "每晚最高预算（元）"},
            },
            "required": ["city", "check_in", "nights"],
            "additionalProperties": False,
        },
    },
    {
        "name": "query_stock_price",
        "description": "查询指定股票的实时或最新收盘价格。",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string", "description": "股票代码，如 AAPL、0700、600519"},
                "market": {"type": "string", "enum": ["US", "HK", "CN"], "description": "所属证券市场"},
            },
            "required": ["symbol"],
            "additionalProperties": False,
        },
    },
    # --- 研发与运维 (4) ---
    {
        "name": "search_github_issues",
        "description": "在指定 GitHub 仓库中按关键词搜索 Issue。",
        "parameters": {
            "type": "object",
            "properties": {
                "repo": {"type": "string", "description": "仓库名，格式 owner/name"},
                "query": {"type": "string", "description": "搜索关键词"},
                "state": {"type": "string", "enum": ["open", "closed", "all"], "description": "Issue 状态"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "description": "返回最大条数"},
            },
            "required": ["repo", "query"],
            "additionalProperties": False,
        },
    },
    {
        "name": "create_jira_ticket",
        "description": "在 Jira 项目中创建一条工单（缺陷/任务/需求）。",
        "parameters": {
            "type": "object",
            "properties": {
                "project": {"type": "string", "description": "Jira 项目代号，如 AGENT、INFRA"},
                "summary": {"type": "string", "description": "工单标题摘要"},
                "issue_type": {"type": "string", "enum": ["bug", "task", "story"], "description": "工单类型"},
                "priority": {"type": "string", "enum": ["low", "medium", "high", "critical"], "description": "优先级"},
            },
            "required": ["project", "summary", "issue_type"],
            "additionalProperties": False,
        },
    },
    {
        "name": "query_service_metrics",
        "description": "查询线上微服务的监控指标。",
        "parameters": {
            "type": "object",
            "properties": {
                "service_name": {"type": "string", "description": "服务名称"},
                "metric": {"type": "string", "enum": ["qps", "latency_p99", "error_rate", "cpu_usage"], "description": "指标名"},
                "time_range": {"type": "string", "enum": ["15m", "1h", "6h", "24h"], "description": "时间窗口"},
            },
            "required": ["service_name", "metric", "time_range"],
            "additionalProperties": False,
        },
    },
    {
        "name": "run_readonly_sql",
        "description": "在指定数据库上执行只读 SELECT 查询。",
        "parameters": {
            "type": "object",
            "properties": {
                "database": {"type": "string", "description": "数据库名称"},
                "sql": {"type": "string", "description": "只读 SELECT SQL 语句"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 1000, "description": "最大返回行数"},
            },
            "required": ["database", "sql"],
            "additionalProperties": False,
        },
    },
    # --- 文档与知识库 (3) ---
    {
        "name": "search_knowledge_base",
        "description": "在企业内部知识库中检索相关文档。",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "检索问题或关键词"},
                "department": {"type": "string", "enum": ["engineering", "hr", "finance", "product", "all"], "description": "限定部门"},
                "top_k": {"type": "integer", "minimum": 1, "maximum": 20, "description": "返回文档数量"},
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "name": "summarize_document",
        "description": "对指定 ID 的内部文档生成摘要。",
        "parameters": {
            "type": "object",
            "properties": {
                "doc_id": {"type": "string", "description": "文档唯一编号"},
                "max_words": {"type": "integer", "minimum": 50, "maximum": 1000, "description": "摘要最大字数"},
                "style": {"type": "string", "enum": ["bullet", "paragraph"], "description": "输出格式"},
            },
            "required": ["doc_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "translate_text",
        "description": "将输入文本翻译为指定目标语言。",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "待翻译原文"},
                "target_lang": {"type": "string", "enum": ["en", "zh", "ja", "fr", "de"], "description": "目标语言代码"},
                "formal": {"type": "boolean", "description": "是否使用正式书面语气"},
            },
            "required": ["text", "target_lang"],
            "additionalProperties": False,
        },
    },
]

TOOL_MAP = {t["name"]: t for t in TOOLS}
