# news_stock_agent — 新闻热搜对股价预测助手(聚焦 AI 产业)

每天爬取各大新闻媒体热搜,按媒体可信度加权分析对各行业的利好/利空影响,输出当日投资参考报告,重点覆盖 AI 产业链(算力/芯片、大模型/应用、机器人/智驾、数据中心/云)。

## 用法

```bash
pip install requests
python3 main.py
python3 main.py --mock
python3 main.py --date 2026-07-08 --output output
```

## 模块

| 文件 | 职责 |
|------|------|
| `main.py` | 入口,串起 爬取→分析→建议→报告 四步 |
| `crawler.py` | 微博/百度/华尔街见闻/36氪/IT之家 热搜爬虫 |
| `analyzer.py` | 行业归类 + 情绪打分;`AIModelClient` 为 AI 模型接口占位 |
| `advisor.py` | 行业得分 → 建议档位 → Markdown 报告 |
| `config.py` | 媒体权重、行业关键词、情绪词、建议阈值 |

## 输出

`output/{date}/report.md`(当日报告)、`raw_news.json`(原始热搜)、`analysis.json`(逐条分析+行业汇总)。

## 接入 AI 分析模型(TODO)

实现 `analyzer.AIModelClient.analyze()`,输入新闻列表、输出与规则路径同构的逐条结果,然后运行时传 `--ai-endpoint <url>` 即自动切换到模型路径。

> 免责声明:程序自动生成,仅供研究参考,不构成投资建议。
