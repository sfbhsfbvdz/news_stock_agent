# news_stock_agent — 新闻热搜对股价预测助手(聚焦 AI 产业)

每个主流媒体平台是**独立可调用的能力模块**:单独爬取热搜/热帖 → 单独分析行业影响 → 单独输出该平台的基本面推荐与投资建议;最后按平台权重加权汇总出**全平台综合建议**,重点覆盖 AI 产业链(算力/芯片、大模型/应用、机器人/智驾、数据中心/云)。

## 用法

```bash
pip install requests
python3 main.py
python3 main.py --mock
python3 main.py --platform weibo
python3 main.py --platform twitter,weibo,douyin
python3 main.py --accounts twitter:elonmusk,weibo:xxx
```

## 平台能力(platforms/)

| 平台 | 模块 | 状态 |
|------|------|------|
| 微博 / B站 / 抖音 | weibo.py / bilibili.py / douyin.py | 公开接口实时爬取 |
| 百度 / 华尔街见闻 / 36氪 / IT之家 | news_media.py | 公开接口实时爬取 |
| Twitter(X) / Instagram / Facebook / TikTok | 各自独立模块 | 需官方 API 凭据,**接口已预留**(mock 可跑) |

每个平台继承 `platforms/base.py:PlatformAgent`,单独调用:`get_platform("weibo").run()`。

## 其他模块

| 文件 | 职责 |
|------|------|
| `main.py` | 入口:逐平台执行 → 加权汇总 → 综合报告 |
| `analyzer.py` | 行业归类 + 情绪打分;`AIModelClient` 为 AI 模型接口占位 |
| `advisor.py` | 建议档位 + 单平台/综合两种报告渲染 |
| `account_watcher.py` | **个人账号内容分析接口(预留)**,`--accounts platform:id` |
| `config.py` | 平台权重、行业关键词、情绪词、建议阈值 |

## 输出

`output/{date}/platform_{key}.md`(每平台一份)、`report.md`(综合)、`analysis.json`(全部结构化结果)。

## 预留接口(TODO)

1. **AI 分析模型**:实现 `analyzer.AIModelClient.analyze()`,运行时 `--ai-endpoint <url>` 自动切换。
2. **海外平台实时数据**:在对应平台模块填 credentials 并实现 `fetch_hot()`。
3. **个人账号分析**:实现 `account_watcher.AccountWatcher.fetch_posts()`。

> 免责声明:程序自动生成,仅供研究参考,不构成投资建议。
