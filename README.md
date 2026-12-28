# 水风光预测、调度、电力市场与电碳协同精选

[订阅 RSS](https://raw.githubusercontent.com/kun678ba/paper-feed/main/filtered_feed.xml) · [查看各刊抓取情况](https://github.com/kun678ba/paper-feed/actions/workflows/rss_action.yaml)

基于 [Paper-Feed](https://github.com/Jarvis-Towne/paper-feed)。每两天更新一次。GitHub Actions 每天北京时间 17:05 检查日期，以 2026 年 12 月 28 日为起点，间隔偶数天时抓取和发布。手动运行可立即更新，代码推送只执行测试。关闭 AI 总结，无需模型密钥。公开仓库长时间无活动后若定时任务暂停，请到 Actions 重新启用。

[sources.json](sources.json) 配置 15 刊。优先使用出版社 RSS，IEEE 结合 Crossref 和 OpenAlex，其他来源失败时尝试 OpenAlex。可用摘要参与匹配，缺少摘要时按题名判断。来源可能有延迟或遗漏，关注每次执行的摘要表，抓取失败会单独显示。

[keywords.dat](keywords.dat) 每行一个条件，同一行的大写 AND 要求同时命中。原有三个方向在关键词初筛后按题名精选。电碳协同独立按题名筛选，覆盖电碳市场、低碳调度、发电侧碳交易、配额与履约、电碳价格传导、电力碳排放核算、电碳绿证协同及碳约束下的新能源消纳。继续排除储能和抽水蓄能。RSS 保留最近收录的 10000 条，历史标识长期保留用于去重。RSS 日期为首次收录时间，正式发表日期见论文页面。

在 Zotero 中通过「新建订阅」添加上述 RSS 链接。仅展示题名、期刊与论文链接，按需手动收藏。工作流仅调用 monitor.py 和上游筛选函数，不调用 AI 服务。
