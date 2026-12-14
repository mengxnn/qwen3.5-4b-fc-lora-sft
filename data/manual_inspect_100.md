# 人工抽检样本（100 条）

## #1 [neg_missing_param] (候选工具: query_service_metrics, run_readonly_sql, send_email, create_jira_ticket)
- **Query**: 帮我在 Jira 里提个工单，优先级设为 critical。
- **Target**: `请补充项目代号、工单标题，以及工单类型是 bug、task 还是 story。`

## #2 [neg_missing_param] (候选工具: search_knowledge_base, translate_text, send_email, create_jira_ticket)
- **Query**: 查查工程部门的内部知识库，给我 5 条结果。
- **Target**: `请问要搜索什么内容或关键词？`

## #3 [positive] (候选工具: search_knowledge_base, create_calendar_event, send_email)
- **Query**: 帮我查一下知识库里关于单点登录接入流程的文档。
- **Target**: `{"name": "search_knowledge_base", "arguments": {"query": "单点登录接入流程"}}`

## #4 [positive] (候选工具: query_service_metrics, query_calendar_events, create_calendar_event, search_flights)
- **Query**: 给陈女士找机票：2027年2月14日，巴黎戴高乐机场出发，目的地伦敦希思罗机场，business class。
- **Target**: `{"name": "search_flights", "arguments": {"origin": "巴黎戴高乐机场", "destination": "伦敦希思罗机场", "departure_date": "2027-02-14", "cabin_class": "business"}}`

## #5 [neg_chitchat] (候选工具: query_service_metrics, search_flights, run_readonly_sql)
- **Query**: 数据库中的主键是什么意思？
- **Target**: `主键是用于唯一标识数据库表中每一行的一个或一组字段，其值不能重复，也不能为 NULL。例如，用户表中的用户编号可以作为主键。`

## #6 [positive] (候选工具: book_hotel, get_weather, send_email, query_stock_price)
- **Query**: 发一封报价跟进邮件给 sales@bluecloud.com，抄送采购部 procurement@example.com 和财务部 finance@example.com。主题写“云存储报价跟进”，正文写“您好，请于2027年1月9日前发送 BlueCloud 10TB 云存储服务的年度报价，谢谢。”
- **Target**: `{"name": "send_email", "arguments": {"to": "sales@bluecloud.com", "subject": "云存储报价跟进", "body": "您好，请于2027年1月9日前发送 BlueCloud 10TB 云存储服务的年度报价，谢谢。", "cc": ["procurement@example.com", "finance@example.com"]}}`

## #7 [positive] (候选工具: get_weather, create_calendar_event, query_calendar_events, translate_text, summarize_document)
- **Query**: 记录一下：2027-03-27 16:45 在上海徐汇滨江跑道进行「春季慢跑」，计划 1 小时。
- **Target**: `{"name": "create_calendar_event", "arguments": {"title": "春季慢跑", "start_time": "2027-03-27 16:45", "duration_minutes": 60, "location": "上海徐汇滨江跑道"}}`

## #8 [positive] (候选工具: send_email, summarize_document, create_calendar_event, translate_text)
- **Query**: 帮我概括一下内部文档 DOC-20261203-001。
- **Target**: `{"name": "summarize_document", "arguments": {"doc_id": "DOC-20261203-001"}}`

## #9 [positive] (候选工具: query_service_metrics, translate_text, get_weather, create_jira_ticket)
- **Query**: OPS 项目，新建 task：「整理 2026-12-21 成都机房巡检记录」，不用设置优先级。
- **Target**: `{"name": "create_jira_ticket", "arguments": {"project": "OPS", "summary": "整理 2026-12-21 成都机房巡检记录", "issue_type": "task"}}`

## #10 [positive] (候选工具: create_calendar_event, translate_text, run_readonly_sql, create_jira_ticket)
- **Query**: 创建日程「论文开题讨论」，定在2027年3月28日下午3点20分，持续50分钟，参加者是李教授和苏然。
- **Target**: `{"name": "create_calendar_event", "arguments": {"title": "论文开题讨论", "start_time": "2027-03-28 15:20", "duration_minutes": 50, "attendees": ["李教授", "苏然"]}}`

## #11 [neg_out_of_scope] (候选工具: search_github_issues, query_service_metrics, translate_text)
- **Query**: 在 GitHub 的 octocat/Hello-World 仓库创建一个标题为“修复登录问题”的 Issue。
- **Target**: `当前工具只能搜索 GitHub Issue，不支持创建 Issue。`

## #12 [positive] (候选工具: get_weather, query_service_metrics, summarize_document)
- **Query**: 出门前确认一下墨尔本天气，温度请用华氏度显示。
- **Target**: `{"name": "get_weather", "arguments": {"city": "墨尔本", "unit": "fahrenheit"}}`

## #13 [positive] (候选工具: create_calendar_event, search_github_issues, create_jira_ticket, book_hotel, translate_text)
- **Query**: 给项目组订深圳的住宿：2人，2027-02-08入住，连续住7晚，单晚价格上限为650.5元。
- **Target**: `{"name": "book_hotel", "arguments": {"city": "深圳", "check_in": "2027-02-08", "nights": 7, "guests": 2, "max_price": 650.5}}`

## #14 [neg_out_of_scope] (候选工具: translate_text, search_github_issues, search_knowledge_base, send_email)
- **Query**: 帮我从附近的餐厅点一份宫保鸡丁，送到公司前台。
- **Target**: `当前工具不支持点外卖或安排配送。`

## #15 [positive] (候选工具: search_flights, summarize_document, query_calendar_events, get_weather, send_email)
- **Query**: 向 finance@example.com 发送一封主题为“发票信息核对”的邮件，正文请用：王经理，请核对2026年12月28日成都培训费用的发票信息。
- **Target**: `{"name": "send_email", "arguments": {"to": "finance@example.com", "subject": "发票信息核对", "body": "王经理，请核对2026年12月28日成都培训费用的发票信息。"}}`

## #16 [neg_out_of_scope] (候选工具: get_weather, create_calendar_event, set_reminder)
- **Query**: 把数据库里的测试用户表删除。
- **Target**: `当前工具不支持操作数据库或删除数据表。`

## #17 [positive] (候选工具: send_email, search_knowledge_base, query_service_metrics)
- **Query**: 请查找张敏整理的差旅报销票据要求，返回 3 份相关文档就好。
- **Target**: `{"name": "search_knowledge_base", "arguments": {"query": "张敏 差旅报销票据要求", "top_k": 3}}`

## #18 [positive] (候选工具: translate_text, summarize_document, search_flights, query_calendar_events, create_calendar_event)
- **Query**: 我要快速浏览 2027 年 3 月 8 日的内部物流报告，文档 ID 是 LOG-GZ-308，摘要上限设为 50 字。
- **Target**: `{"name": "summarize_document", "arguments": {"doc_id": "LOG-GZ-308", "max_words": 50}}`

## #19 [neg_missing_param] (候选工具: get_weather, set_reminder, search_flights, summarize_document, query_service_metrics)
- **Query**: 麻烦摘要一下我刚才提到的文档，摘要上限设为 500 字。
- **Target**: `请补充一下该文档的唯一编号。`

## #20 [positive] (候选工具: create_jira_ticket, book_hotel, send_email)
- **Query**: 记录一下：Jira 项目 MOBILE，类型 bug，标题“2027-03-02 iOS 客户端切换深色模式后按钮文字不可见”。
- **Target**: `{"name": "create_jira_ticket", "arguments": {"project": "MOBILE", "summary": "2027-03-02 iOS 客户端切换深色模式后按钮文字不可见", "issue_type": "bug"}}`

## #21 [positive] (候选工具: search_knowledge_base, create_jira_ticket, query_service_metrics, create_calendar_event, set_reminder)
- **Query**: 请帮我在日历里安排一个「年度体检」：2026年12月8日上午9点开始，持续90分钟。
- **Target**: `{"name": "create_calendar_event", "arguments": {"title": "年度体检", "start_time": "2026-12-08 09:00", "duration_minutes": 90}}`

## #22 [positive] (候选工具: create_jira_ticket, query_stock_price, run_readonly_sql)
- **Query**: 2026年12月18日的投资笔记还差一项：现在查一下股票代码 MSFT 的最新价格。
- **Target**: `{"name": "query_stock_price", "arguments": {"symbol": "MSFT"}}`

## #23 [neg_out_of_scope] (候选工具: translate_text, search_github_issues, search_knowledge_base, send_email)
- **Query**: 帮我把GitHub仓库里的第42号Issue关闭。
- **Target**: `当前工具只能搜索GitHub Issue，不支持关闭Issue。`

## #24 [positive] (候选工具: query_calendar_events, search_knowledge_base, create_jira_ticket, query_stock_price, search_flights)
- **Query**: 我给自己定了2027年3月5日的复盘计划。先查下 MSFT 的最新股价，不用限定市场。
- **Target**: `{"name": "query_stock_price", "arguments": {"symbol": "MSFT"}}`

## #25 [positive] (候选工具: get_weather, set_reminder, query_service_metrics, create_jira_ticket)
- **Query**: 请在2026年12月3日早上9:20提醒我给林医生打电话预约复诊。
- **Target**: `{"name": "set_reminder", "arguments": {"content": "给林医生打电话预约复诊", "remind_at": "2026-12-03 09:20"}}`

## #26 [neg_out_of_scope] (候选工具: create_jira_ticket, run_readonly_sql, send_email, create_calendar_event)
- **Query**: 删除测试数据库 test_db 里的所有表。
- **Target**: `当前数据库工具仅支持只读查询，不能删除表。`

## #27 [positive] (候选工具: create_calendar_event, book_hotel, send_email)
- **Query**: 帮我约一次成都客户拜访，标题就叫“成都客户拜访”，时间是2027年2月14日上午9点到下午5点，参与人有赵倩、周宁和Alex，地点是成都天府软件园A区。
- **Target**: `{"name": "create_calendar_event", "arguments": {"title": "成都客户拜访", "start_time": "2027-02-14 09:00", "duration_minutes": 480, "attendees": ["赵倩", "周宁", "Alex"], "location": "成都天府软件园A区"}}`

## #28 [positive] (候选工具: get_weather, search_knowledge_base, book_hotel, search_github_issues)
- **Query**: 出差去成都，麻烦预订2026年12月18日入住的酒店，住3晚，同行共2人。
- **Target**: `{"name": "book_hotel", "arguments": {"city": "成都", "check_in": "2026-12-18", "nights": 3, "guests": 2}}`

## #29 [positive] (候选工具: create_calendar_event, create_jira_ticket, search_knowledge_base, query_stock_price)
- **Query**: 行情小助手，请查询股票代码 000858 在中国内地市场的实时或最新收盘价格。
- **Target**: `{"name": "query_stock_price", "arguments": {"symbol": "000858", "market": "CN"}}`

## #30 [neg_chitchat] (候选工具: summarize_document, search_flights, search_github_issues, create_jira_ticket)
- **Query**: 今天有点累，不想做事怎么办？
- **Target**: `累的时候先允许自己休息一会儿，喝点水或活动一下。如果还有必须完成的事，可以只挑最重要的一件，从小步骤开始。`

## #31 [positive] (候选工具: search_github_issues, summarize_document, translate_text, run_readonly_sql, query_calendar_events)
- **Query**: 请用只读查询检查 finance 库的 payments 表：payment_date 为 2027-03-18、currency 为 CNY 时，按 status 分组统计笔数，最多返回 10 行。
- **Target**: `{"name": "run_readonly_sql", "arguments": {"database": "finance", "sql": "SELECT status, COUNT(*) AS payment_count FROM payments WHERE payment_date = '2027-03-18' AND currency = 'CNY' GROUP BY status", "limit": 10}}`

## #32 [positive] (候选工具: book_hotel, send_email, create_calendar_event, run_readonly_sql, search_github_issues)
- **Query**: 给我安排一趟厦门住宿，2027年1月2日入住，住到1月5日退房，每晚最多花450.5元。
- **Target**: `{"name": "book_hotel", "arguments": {"city": "厦门", "check_in": "2027-01-02", "nights": 3, "max_price": 450.5}}`

## #33 [positive] (候选工具: create_jira_ticket, get_weather, book_hotel)
- **Query**: 帮我预订杭州的酒店，2026年12月5日入住，住2晚。
- **Target**: `{"name": "book_hotel", "arguments": {"city": "杭州", "check_in": "2026-12-05", "nights": 2}}`

## #34 [positive] (候选工具: create_jira_ticket, query_calendar_events, translate_text, create_calendar_event)
- **Query**: 给 MOBILE 项目开一个 story：2027-02-06 增加深色模式下的消息气泡样式。
- **Target**: `{"name": "create_jira_ticket", "arguments": {"project": "MOBILE", "summary": "2027-02-06 增加深色模式下的消息气泡样式", "issue_type": "story"}}`

## #35 [positive] (候选工具: translate_text, summarize_document, search_flights, search_knowledge_base)
- **Query**: 我要读 2027 年 3 月 8 日的成都市场调研报告，内部 ID 是 CD-MKT-0308。先给我一份最多 1000 字的摘要。
- **Target**: `{"name": "summarize_document", "arguments": {"doc_id": "CD-MKT-0308", "max_words": 1000}}`

## #36 [positive] (候选工具: run_readonly_sql, send_email, summarize_document, create_calendar_event)
- **Query**: 麻烦代我发邮件给 vendor@cloudservice.com，抄送采购负责人 procurement@example.com 和财务 finance@example.com。标题：续费报价请求。内容：请提供云存储服务2027年度的续费报价，并于2026年12月18日前回复。
- **Target**: `{"name": "send_email", "arguments": {"to": "vendor@cloudservice.com", "subject": "续费报价请求", "body": "请提供云存储服务2027年度的续费报价，并于2026年12月18日前回复。", "cc": ["procurement@example.com", "finance@example.com"]}}`

## #37 [positive] (候选工具: get_weather, search_knowledge_base, create_calendar_event)
- **Query**: 安排一场「产品路线图讨论」：2026年12月18日14:30开始，开90分钟，参会人是林岚和周启明。
- **Target**: `{"name": "create_calendar_event", "arguments": {"title": "产品路线图讨论", "start_time": "2026-12-18 14:30", "duration_minutes": 90, "attendees": ["林岚", "周启明"]}}`

## #38 [positive] (候选工具: translate_text, query_stock_price, search_knowledge_base, create_jira_ticket)
- **Query**: 请帮成都团队在 OPS 项目里建个任务，标题定为“准备 2027 年 3 月 22 日的数据库切换演练”。
- **Target**: `{"name": "create_jira_ticket", "arguments": {"project": "OPS", "summary": "准备 2027 年 3 月 22 日的数据库切换演练", "issue_type": "task"}}`

## #39 [positive] (候选工具: summarize_document, search_github_issues, query_stock_price, run_readonly_sql, query_service_metrics)
- **Query**: 在 inventory 数据库里，从 products 表找库存 stock 小于 10 的商品，返回 product_id、product_name 和 stock，按 stock 升序排列，返回行数上限设为 100。
- **Target**: `{"name": "run_readonly_sql", "arguments": {"database": "inventory", "sql": "SELECT product_id, product_name, stock FROM products WHERE stock < 10 ORDER BY stock ASC", "limit": 100}}`

## #40 [positive] (候选工具: search_flights, summarize_document, book_hotel, search_github_issues, translate_text)
- **Query**: 小林和我计划2027年3月12日到厦门，订酒店住一晚，两位入住，每晚最多800元。
- **Target**: `{"name": "book_hotel", "arguments": {"city": "厦门", "check_in": "2027-03-12", "nights": 1, "guests": 2, "max_price": 800}}`

## #41 [positive] (候选工具: send_email, create_jira_ticket, query_service_metrics, translate_text, create_calendar_event)
- **Query**: 帮我在日历上安排一个“年度总结写作”，2026年12月18日早上9点开始，持续90分钟。
- **Target**: `{"name": "create_calendar_event", "arguments": {"title": "年度总结写作", "start_time": "2026-12-18 09:00", "duration_minutes": 90}}`

## #42 [positive] (候选工具: search_knowledge_base, get_weather, search_github_issues, create_calendar_event, query_service_metrics)
- **Query**: 给妈妈看看厦门的天气。
- **Target**: `{"name": "get_weather", "arguments": {"city": "厦门"}}`

## #43 [neg_out_of_scope] (候选工具: search_flights, run_readonly_sql, book_hotel, create_calendar_event, translate_text)
- **Query**: 帮我查一下快递单号 SF1234567890 的物流进度。
- **Target**: `当前工具不支持查询快递物流。`

## #44 [positive] (候选工具: translate_text, run_readonly_sql, send_email, query_stock_price, query_service_metrics)
- **Query**: 给客户发邮件用，请以正式书面语译成日语：李明将于2027年1月15日抵达东京，参加项目启动会。
- **Target**: `{"name": "translate_text", "arguments": {"text": "李明将于2027年1月15日抵达东京，参加项目启动会。", "target_lang": "ja", "formal": true}}`

## #45 [positive] (候选工具: translate_text, search_flights, create_calendar_event, query_stock_price, summarize_document)
- **Query**: 麻烦查下2027年3月28日西安飞乌鲁木齐的经济舱，我要安排返程。
- **Target**: `{"name": "search_flights", "arguments": {"origin": "西安", "destination": "乌鲁木齐", "departure_date": "2027-03-28", "cabin_class": "economy"}}`

## #46 [positive] (候选工具: run_readonly_sql, search_knowledge_base, query_service_metrics)
- **Query**: 麻烦用 inventory 数据库看看 products 表里 warehouse_city 为成都且 stock 小于 20 的商品，返回 product_id、product_name 和 stock，按 stock 升序排列，工具返回上限设为 50。
- **Target**: `{"name": "run_readonly_sql", "arguments": {"database": "inventory", "sql": "SELECT product_id, product_name, stock FROM products WHERE warehouse_city = '成都' AND stock < 20 ORDER BY stock ASC", "limit": 50}}`

## #47 [positive] (候选工具: translate_text, query_calendar_events, query_stock_price, create_jira_ticket)
- **Query**: 请查询 2027 年 2 月 6 日的日程列表，我要核对当天的安排。
- **Target**: `{"name": "query_calendar_events", "arguments": {"date": "2027-02-06"}}`

## #48 [positive] (候选工具: summarize_document, query_calendar_events, search_github_issues, book_hotel, translate_text)
- **Query**: 把这条产品提示翻成英文，别用正式书面语：`登录失败，请检查密码后重试。`
- **Target**: `{"name": "translate_text", "arguments": {"text": "登录失败，请检查密码后重试。", "target_lang": "en", "formal": false}}`

## #49 [positive] (候选工具: translate_text, create_calendar_event, send_email, search_flights, run_readonly_sql)
- **Query**: 我想给法国朋友发消息，翻成法语就好，用非正式语气：周六来我家吃火锅吧！
- **Target**: `{"name": "translate_text", "arguments": {"text": "周六来我家吃火锅吧！", "target_lang": "fr", "formal": false}}`

## #50 [positive] (候选工具: create_calendar_event, query_calendar_events, get_weather)
- **Query**: 2027 年 1 月 21 日有没有标题含“王晓宁”的日程？帮我查查。
- **Target**: `{"name": "query_calendar_events", "arguments": {"date": "2027-01-21", "keyword": "王晓宁"}}`

## #51 [positive] (候选工具: search_github_issues, query_stock_price, query_service_metrics, create_jira_ticket)
- **Query**: 我正在整理 2027 年 1 月 15 日的投资笔记，请查一下港股 1810 的最新股价。
- **Target**: `{"name": "query_stock_price", "arguments": {"symbol": "1810", "market": "HK"}}`

## #52 [positive] (候选工具: send_email, search_flights, search_github_issues, query_calendar_events, query_stock_price)
- **Query**: 为 2027-01-09 的北京发布会做准备：到 vercel/next.js 的 Issue 中搜 build cache，open 和 closed 都要，最多 50 条。
- **Target**: `{"name": "search_github_issues", "arguments": {"repo": "vercel/next.js", "query": "build cache", "state": "all", "limit": 50}}`

## #53 [positive] (候选工具: book_hotel, create_jira_ticket, create_calendar_event)
- **Query**: OPS 项目请记一条缺陷：2027-03-02 成都监控服务的 CPU 告警阈值未生效。
- **Target**: `{"name": "create_jira_ticket", "arguments": {"project": "OPS", "summary": "2027-03-02 成都监控服务的 CPU 告警阈值未生效", "issue_type": "bug"}}`

## #54 [positive] (候选工具: search_github_issues, book_hotel, translate_text, create_calendar_event, query_service_metrics)
- **Query**: 风控复盘需要数据：查询 risk-engine 过去 24 小时的 error_rate，谢谢。
- **Target**: `{"name": "query_service_metrics", "arguments": {"service_name": "risk-engine", "metric": "error_rate", "time_range": "24h"}}`

## #55 [positive] (候选工具: summarize_document, search_github_issues, send_email)
- **Query**: 查一下 grafana/grafana 仓库中与“2027-02-03 dashboard rendering”有关的 Issue，打开和关闭的都要。
- **Target**: `{"name": "search_github_issues", "arguments": {"repo": "grafana/grafana", "query": "2027-02-03 dashboard rendering", "state": "all"}}`

## #56 [positive] (候选工具: run_readonly_sql, search_knowledge_base, search_github_issues)
- **Query**: 请在数据库 sales_prod 中查询 orders 表里 2026-12-05 的订单，返回 order_id 和 amount；日期字段叫 order_date。
- **Target**: `{"name": "run_readonly_sql", "arguments": {"database": "sales_prod", "sql": "SELECT order_id, amount FROM orders WHERE order_date = '2026-12-05'"}}`

## #57 [positive] (候选工具: set_reminder, create_jira_ticket, search_github_issues, create_calendar_event, search_flights)
- **Query**: 为了准备 2027 年 3 月 22 日的分享，帮阿梅在 rust-lang/rust 的 Issue 中查关键词 borrow checker。
- **Target**: `{"name": "search_github_issues", "arguments": {"repo": "rust-lang/rust", "query": "borrow checker"}}`

## #58 [positive] (候选工具: translate_text, search_github_issues, set_reminder)
- **Query**: 帮我把这句法语转成中文：« Le musée est fermé le lundi. »
- **Target**: `{"name": "translate_text", "arguments": {"text": "Le musée est fermé le lundi.", "target_lang": "zh"}}`

## #59 [positive] (候选工具: create_jira_ticket, book_hotel, set_reminder, search_github_issues, search_knowledge_base)
- **Query**: 我们一家四口计划于2026-12-24到哈尔滨，麻烦预订酒店，连住3晚。
- **Target**: `{"name": "book_hotel", "arguments": {"city": "哈尔滨", "check_in": "2026-12-24", "nights": 3, "guests": 4}}`

## #60 [positive] (候选工具: query_calendar_events, send_email, search_knowledge_base)
- **Query**: 请跨所有部门搜索 2027年3月9日深圳办公室搬迁的通知和员工指引，返回 20 份文档。
- **Target**: `{"name": "search_knowledge_base", "arguments": {"query": "2027年3月9日深圳办公室搬迁通知和员工指引", "department": "all", "top_k": 20}}`

## #61 [positive] (候选工具: query_calendar_events, book_hotel, summarize_document)
- **Query**: 内部文档 ID 是 PAY-INC-20270203。请用 bullet 格式总结，摘要上限设为 50 字。
- **Target**: `{"name": "summarize_document", "arguments": {"doc_id": "PAY-INC-20270203", "max_words": 50, "style": "bullet"}}`

## #62 [positive] (候选工具: search_flights, get_weather, run_readonly_sql)
- **Query**: 小林准备 2026-12-24 从广州飞成都，看看有哪些经济舱航班。
- **Target**: `{"name": "search_flights", "arguments": {"origin": "广州", "destination": "成都", "departure_date": "2026-12-24", "cabin_class": "economy"}}`

## #63 [positive] (候选工具: query_service_metrics, run_readonly_sql, create_jira_ticket, book_hotel)
- **Query**: 请为我的杭州出差预订酒店：check-in 2027-02-08，住宿5晚，每晚预算不超过650元。
- **Target**: `{"name": "book_hotel", "arguments": {"city": "杭州", "check_in": "2027-02-08", "nights": 5, "max_price": 650}}`

## #64 [positive] (候选工具: query_stock_price, query_service_metrics, search_github_issues, summarize_document)
- **Query**: 帮我看看 AAPL 现在多少钱？
- **Target**: `{"name": "query_stock_price", "arguments": {"symbol": "AAPL"}}`

## #65 [positive] (候选工具: summarize_document, book_hotel, search_flights, create_calendar_event)
- **Query**: 2027-01-03，深圳宝安机场出发，到成都天府机场，查经济舱。
- **Target**: `{"name": "search_flights", "arguments": {"origin": "深圳宝安机场", "destination": "成都天府机场", "departure_date": "2027-01-03", "cabin_class": "economy"}}`

## #66 [positive] (候选工具: query_calendar_events, create_jira_ticket, run_readonly_sql, summarize_document, create_calendar_event)
- **Query**: 帮我在日历里记一下：2026年12月3日上午9点开始，做30分钟的季度复盘。
- **Target**: `{"name": "create_calendar_event", "arguments": {"title": "季度复盘", "start_time": "2026-12-03 09:00", "duration_minutes": 30}}`

## #67 [positive] (候选工具: summarize_document, query_calendar_events, query_stock_price, send_email)
- **Query**: 我在上海做投资笔记，请查询 A 股 600519 的最新价格。
- **Target**: `{"name": "query_stock_price", "arguments": {"symbol": "600519", "market": "CN"}}`

## #68 [positive] (候选工具: create_calendar_event, query_calendar_events, query_stock_price, run_readonly_sql)
- **Query**: 创建日程：2026-12-19 14:30 开始，标题是「产品路线图讨论」，开一个小时，参会人有林悦和陈墨。
- **Target**: `{"name": "create_calendar_event", "arguments": {"title": "产品路线图讨论", "start_time": "2026-12-19 14:30", "duration_minutes": 60, "attendees": ["林悦", "陈墨"]}}`

## #69 [positive] (候选工具: query_service_metrics, send_email, summarize_document, search_flights, query_stock_price)
- **Query**: 2026 年 12 月 18 日，北京机房的值班同学小林发现订单响应变慢了。请查询 order-service 最近 1 小时的 P99 延迟。
- **Target**: `{"name": "query_service_metrics", "arguments": {"service_name": "order-service", "metric": "latency_p99", "time_range": "1h"}}`

## #70 [positive] (候选工具: send_email, create_calendar_event, query_calendar_events, create_jira_ticket, search_flights)
- **Query**: 请在 AGENT 项目建一条缺陷，标题是“2026-12-03 智能客服无法识别订单号”。
- **Target**: `{"name": "create_jira_ticket", "arguments": {"project": "AGENT", "summary": "2026-12-03 智能客服无法识别订单号", "issue_type": "bug"}}`

## #71 [positive] (候选工具: search_flights, book_hotel, create_jira_ticket, set_reminder, search_knowledge_base)
- **Query**: 2027年1月25号，从东京去大阪，航班查一查就行。
- **Target**: `{"name": "search_flights", "arguments": {"origin": "东京", "destination": "大阪", "departure_date": "2027-01-25"}}`

## #72 [positive] (候选工具: summarize_document, query_calendar_events, send_email, search_flights, run_readonly_sql)
- **Query**: 想看看 support_db 中 tickets 表里负责人 assignee 是王芳、状态 status 为 open 的工单，所有列都返回，最多 20 条。
- **Target**: `{"name": "run_readonly_sql", "arguments": {"database": "support_db", "sql": "SELECT * FROM tickets WHERE assignee = '王芳' AND status = 'open'", "limit": 20}}`

## #73 [neg_out_of_scope] (候选工具: search_github_issues, query_service_metrics, translate_text)
- **Query**: 帮我把支付服务的实例数量扩容到十个。
- **Target**: `当前工具可以查询部分服务指标，但不支持扩容服务实例。`

## #74 [positive] (候选工具: send_email, set_reminder, summarize_document, search_github_issues, query_stock_price)
- **Query**: 设置周提醒：2027年3月2日16:20开始，检查 AWS 测试环境的费用账单。
- **Target**: `{"name": "set_reminder", "arguments": {"content": "检查 AWS 测试环境的费用账单", "remind_at": "2027-03-02 16:20", "repeat": "weekly"}}`

## #75 [positive] (候选工具: book_hotel, search_github_issues, search_knowledge_base)
- **Query**: 我们十人团队2027年1月18日去厦门，准备住7晚，请预订酒店，每晚最高预算1500.5元。
- **Target**: `{"name": "book_hotel", "arguments": {"city": "厦门", "check_in": "2027-01-18", "nights": 7, "guests": 10, "max_price": 1500.5}}`

## #76 [positive] (候选工具: search_github_issues, query_calendar_events, summarize_document, query_stock_price, translate_text)
- **Query**: 正在整理深圳客户的报告，帮我查查代码 000001 的股票最新成交价，属于中国内地市场。
- **Target**: `{"name": "query_stock_price", "arguments": {"symbol": "000001", "market": "CN"}}`

## #77 [positive] (候选工具: summarize_document, create_jira_ticket, query_calendar_events, send_email, search_github_issues)
- **Query**: 查询一下 2026-12-18 标题里包含「项目复盘」的日程。
- **Target**: `{"name": "query_calendar_events", "arguments": {"date": "2026-12-18", "keyword": "项目复盘"}}`

## #78 [positive] (候选工具: book_hotel, get_weather, run_readonly_sql, search_github_issues)
- **Query**: 我们准备在 2027-01-09 做北京站演示。请搜索 grafana/grafana 的 Issue，关键词是 dashboard timezone，不限状态。
- **Target**: `{"name": "search_github_issues", "arguments": {"repo": "grafana/grafana", "query": "dashboard timezone", "state": "all"}}`

## #79 [positive] (候选工具: query_calendar_events, book_hotel, search_github_issues)
- **Query**: 请为张女士一行五人预订西安酒店，入住日期2027年3月10日，连续住三晚，每晚最高800元。
- **Target**: `{"name": "book_hotel", "arguments": {"city": "西安", "check_in": "2027-03-10", "nights": 3, "guests": 5, "max_price": 800}}`

## #80 [positive] (候选工具: query_stock_price, run_readonly_sql, summarize_document)
- **Query**: 请查 finance_db：invoices 表里 2026-12-31 到期且尚未支付的发票有哪些？到期日字段 due_date，支付状态字段 payment_status，未支付值为 unpaid；只需要 invoice_id 和 customer_id。
- **Target**: `{"name": "run_readonly_sql", "arguments": {"database": "finance_db", "sql": "SELECT invoice_id, customer_id FROM invoices WHERE due_date = '2026-12-31' AND payment_status = 'unpaid'"}}`

## #81 [positive] (候选工具: book_hotel, set_reminder, query_calendar_events)
- **Query**: 帮我看看 2026 年 12 月 5 日有哪些日程。
- **Target**: `{"name": "query_calendar_events", "arguments": {"date": "2026-12-05"}}`

## #82 [positive] (候选工具: set_reminder, search_github_issues, translate_text)
- **Query**: 小林在整理 2026-12-18 的故障复盘：请搜索 redis/redis 仓库中已关闭的 replication lag Issue，最多给 15 条。
- **Target**: `{"name": "search_github_issues", "arguments": {"repo": "redis/redis", "query": "replication lag", "state": "closed", "limit": 15}}`

## #83 [positive] (候选工具: book_hotel, summarize_document, query_stock_price, send_email, create_jira_ticket)
- **Query**: 针对内部文档 NJ-20270306-SEC-055 生成摘要，字数上限设为 1000，输出格式用 bullet。
- **Target**: `{"name": "summarize_document", "arguments": {"doc_id": "NJ-20270306-SEC-055", "max_words": 1000, "style": "bullet"}}`

## #84 [neg_out_of_scope] (候选工具: search_github_issues, summarize_document, translate_text, book_hotel, query_stock_price)
- **Query**: 帮我查询顺丰快递单号SF1234567890的物流状态。
- **Target**: `当前工具不支持查询快递物流状态。`

## #85 [positive] (候选工具: create_jira_ticket, query_service_metrics, create_calendar_event, run_readonly_sql)
- **Query**: 搜索体验突然变差了，给我看看 search-api 近 15 分钟的 99 分位延迟。
- **Target**: `{"name": "query_service_metrics", "arguments": {"service_name": "search-api", "metric": "latency_p99", "time_range": "15m"}}`

## #86 [positive] (候选工具: set_reminder, search_knowledge_base, get_weather)
- **Query**: 检索一下 2027 年 3 月 6 日深圳机房的应急演练复盘。
- **Target**: `{"name": "search_knowledge_base", "arguments": {"query": "2027 年 3 月 6 日深圳机房应急演练复盘"}}`

## #87 [positive] (候选工具: search_github_issues, run_readonly_sql, book_hotel, search_flights, send_email)
- **Query**: 帮我给 library@university.edu 写封邮件，邮件标题用“图书续借申请”，正文是“老师您好，我希望将《机器学习基础》的借阅期限延长至2027年3月12日，请问如何办理？”。
- **Target**: `{"name": "send_email", "arguments": {"to": "library@university.edu", "subject": "图书续借申请", "body": "老师您好，我希望将《机器学习基础》的借阅期限延长至2027年3月12日，请问如何办理？"}}`

## #88 [positive] (候选工具: create_calendar_event, search_github_issues, search_knowledge_base, search_flights)
- **Query**: 2027年1月26日，香港国际机场出发、伦敦希思罗机场抵达，有哪些航班？
- **Target**: `{"name": "search_flights", "arguments": {"origin": "香港国际机场", "destination": "伦敦希思罗机场", "departure_date": "2027-01-26"}}`

## #89 [neg_out_of_scope] (候选工具: send_email, run_readonly_sql, translate_text)
- **Query**: 帮我查一下这个快递单号的物流进度：SF1234567890。
- **Target**: `当前工具不支持查询快递物流。`

## #90 [positive] (候选工具: book_hotel, search_flights, set_reminder)
- **Query**: 请从2027年3月7日星期日上午10点半开始，每周提醒我和苏州的赵老师练习口语。
- **Target**: `{"name": "set_reminder", "arguments": {"content": "和苏州的赵老师练习口语", "remind_at": "2027-03-07 10:30", "repeat": "weekly"}}`

## #91 [positive] (候选工具: search_knowledge_base, search_flights, query_service_metrics, run_readonly_sql, send_email)
- **Query**: 对 analytics 数据库运行下面这条只读 SQL，最多返回 1000 行：SELECT user_id, event_type FROM events WHERE event_date = '2027-03-15' AND event_type = 'signup'
- **Target**: `{"name": "run_readonly_sql", "arguments": {"database": "analytics", "sql": "SELECT user_id, event_type FROM events WHERE event_date = '2027-03-15' AND event_type = 'signup'", "limit": 1000}}`

## #92 [positive] (候选工具: get_weather, summarize_document, query_stock_price)
- **Query**: Summarize 一下深圳客服服务在 2027 年 3 月 20 日的故障报告，文档唯一编号是 INC-SZ-CS-320；请列点写，最多 450 字。
- **Target**: `{"name": "summarize_document", "arguments": {"doc_id": "INC-SZ-CS-320", "max_words": 450, "style": "bullet"}}`

## #93 [positive] (候选工具: search_knowledge_base, create_calendar_event, search_flights, translate_text)
- **Query**: 帮我翻成中文：The Aurora service will restart at 02:00 on 2027-01-15.
- **Target**: `{"name": "translate_text", "arguments": {"text": "The Aurora service will restart at 02:00 on 2027-01-15.", "target_lang": "zh"}}`

## #94 [positive] (候选工具: search_knowledge_base, create_calendar_event, book_hotel)
- **Query**: 帮我查一下 Atlas 网关的故障复盘文档。
- **Target**: `{"name": "search_knowledge_base", "arguments": {"query": "Atlas 网关故障复盘"}}`

## #95 [neg_out_of_scope] (候选工具: query_service_metrics, search_knowledge_base, query_stock_price, search_github_issues)
- **Query**: 把客厅空调调到26度并开启制冷模式。
- **Target**: `当前工具不支持控制空调。`

## #96 [positive] (候选工具: search_flights, query_stock_price, set_reminder, send_email)
- **Query**: 麻烦搜索2027年1月18日从西安到昆明的机票，头等舱。
- **Target**: `{"name": "search_flights", "arguments": {"origin": "西安", "destination": "昆明", "departure_date": "2027-01-18", "cabin_class": "first"}}`

## #97 [positive] (候选工具: send_email, create_calendar_event, book_hotel, search_github_issues, query_stock_price)
- **Query**: 给我和赵医生约一个“复诊咨询”，2027年2月19日上午11点20分开始，30分钟就好。
- **Target**: `{"name": "create_calendar_event", "arguments": {"title": "复诊咨询", "start_time": "2027-02-19 11:20", "duration_minutes": 30, "attendees": ["赵医生"]}}`

## #98 [positive] (候选工具: get_weather, query_calendar_events, query_service_metrics)
- **Query**: 告警排查：看下 auth-center 近 24h 的 error_rate，谢啦。
- **Target**: `{"name": "query_service_metrics", "arguments": {"service_name": "auth-center", "metric": "error_rate", "time_range": "24h"}}`

## #99 [positive] (候选工具: set_reminder, create_jira_ticket, query_stock_price)
- **Query**: 2027年1月18日的晨会要用，麻烦看一下港股 0005 的最新股价。
- **Target**: `{"name": "query_stock_price", "arguments": {"symbol": "0005", "market": "HK"}}`

## #100 [positive] (候选工具: search_flights, search_github_issues, create_jira_ticket, query_stock_price)
- **Query**: 查一下 2026-12-18 的发布回顾需要的资料：在 vercel/next.js 的 Issue 中搜索 hydration mismatch，最多返回 8 条。
- **Target**: `{"name": "search_github_issues", "arguments": {"repo": "vercel/next.js", "query": "hydration mismatch", "limit": 8}}`
