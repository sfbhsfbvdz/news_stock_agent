# -*- coding: utf-8 -*-
"""热搜爬虫:从各大新闻媒体抓取当日热搜/快讯,统一输出 NewsItem 列表。

每个爬虫独立 try/except,单个源失败不影响整体流程。
"""
import json
import logging
import re
import time
from dataclasses import dataclass, asdict, field

try:
    import requests
except ImportError:  # mock 模式不依赖 requests,实时爬取才需要
    requests = None

from config import MEDIA_PROFILES

log = logging.getLogger("crawler")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
    ),
}
TIMEOUT = 10


@dataclass
class NewsItem:
    source: str          # 媒体源 key,见 config.MEDIA_PROFILES
    title: str           # 新闻/热搜标题
    url: str = ""        # 原文链接
    rank: int = 0        # 榜单排名(1 为最热)
    heat: float = 0.0    # 热度值(各源口径不同,分析时做归一化)
    ts: float = field(default_factory=time.time)

    def to_dict(self):
        return asdict(self)


def _get_json(url, **kw):
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT, **kw)
    resp.raise_for_status()
    return resp.json()


# ---------------------------------------------------------------------------
# 各媒体源爬虫
# ---------------------------------------------------------------------------

def fetch_weibo():
    """微博热搜榜(公开接口)。"""
    data = _get_json("https://weibo.com/ajax/side/hotSearch")
    items = []
    for i, entry in enumerate(data.get("data", {}).get("realtime", []), 1):
        word = entry.get("word", "").strip()
        if not word:
            continue
        items.append(NewsItem(
            source="weibo", title=word, rank=i,
            heat=float(entry.get("num", 0)),
            url="https://s.weibo.com/weibo?q=%23" + word + "%23",
        ))
    return items


def fetch_baidu():
    """百度热搜(实时榜)。"""
    data = _get_json("https://top.baidu.com/api/board?platform=wise&tab=realtime")
    items = []
    cards = data.get("data", {}).get("cards", [])
    content = cards[0].get("content", []) if cards else []
    for i, entry in enumerate(content, 1):
        title = entry.get("word") or entry.get("query", "")
        if not title:
            continue
        items.append(NewsItem(
            source="baidu", title=title.strip(), rank=i,
            heat=float(entry.get("hotScore", 0)),
            url=entry.get("url", ""),
        ))
    return items


def fetch_wallstreetcn():
    """华尔街见闻实时快讯。"""
    data = _get_json(
        "https://api-one.wallstcn.com/apiv1/content/lives",
        params={"channel": "global-channel", "limit": 30},
    )
    items = []
    for i, entry in enumerate(data.get("data", {}).get("items", []), 1):
        title = entry.get("title") or entry.get("content_text", "")
        title = re.sub(r"<[^>]+>", "", title).strip()
        if not title:
            continue
        items.append(NewsItem(
            source="wallstreetcn", title=title[:120], rank=i,
            heat=float(entry.get("score", 0)),
            url=entry.get("uri", ""),
        ))
    return items


def fetch_kr36():
    """36氪快讯(newsflashes)。"""
    resp = requests.post(
        "https://gateway.36kr.com/api/mis/nav/newsflash/flow",
        headers={**HEADERS, "Content-Type": "application/json"},
        json={"partner_id": "web", "param": {"pageSize": 30, "pageEvent": 0, "siteId": 1, "platformId": 2}},
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    data = resp.json()
    items = []
    flow = data.get("data", {}).get("itemList", [])
    for i, entry in enumerate(flow, 1):
        mat = entry.get("templateMaterial", {})
        title = mat.get("widgetTitle", "").strip()
        if not title:
            continue
        items.append(NewsItem(
            source="kr36", title=title, rank=i,
            url="https://36kr.com/newsflashes/" + str(entry.get("itemId", "")),
        ))
    return items


def fetch_ithome():
    """IT之家 RSS。"""
    resp = requests.get("https://www.ithome.com/rss/", headers=HEADERS, timeout=TIMEOUT)
    resp.raise_for_status()
    titles = re.findall(r"<title><!\[CDATA\[(.*?)\]\]></title>", resp.text)
    links = re.findall(r"<link>(https://www\.ithome\.com/.*?)</link>", resp.text)
    items = []
    for i, title in enumerate(titles[1:31], 1):  # 第一个 title 是频道名
        items.append(NewsItem(
            source="ithome", title=title.strip(), rank=i,
            url=links[i - 1] if i - 1 < len(links) else "",
        ))
    return items


FETCHERS = {
    "weibo": fetch_weibo,
    "baidu": fetch_baidu,
    "wallstreetcn": fetch_wallstreetcn,
    "kr36": fetch_kr36,
    "ithome": fetch_ithome,
}


# ---------------------------------------------------------------------------
# 离线 mock 数据(--mock 时使用,便于无网环境跑通链路 / 调试下游)
# ---------------------------------------------------------------------------
MOCK_NEWS = [
    NewsItem("weibo", "英伟达发布新一代GPU 算力再突破", rank=1, heat=2950000),
    NewsItem("weibo", "某大厂宣布裁员", rank=5, heat=1200000),
    NewsItem("baidu", "国产大模型DeepSeek新版本开源", rank=2, heat=880000),
    NewsItem("wallstreetcn", "台积电月度营收超预期 AI芯片需求强劲", rank=1, heat=95),
    NewsItem("wallstreetcn", "美国拟扩大半导体出口禁令范围", rank=3, heat=90),
    NewsItem("kr36", "人形机器人公司完成新一轮融资 加速量产", rank=4),
    NewsItem("ithome", "苹果AI手机功能升级 iPhone销量增长", rank=6),
    NewsItem("ithome", "多地数据中心液冷改造项目中标结果公布", rank=9),
]


def crawl_all(mock=False):
    """抓取所有媒体源,返回 (news_list, source_status)。"""
    if mock:
        log.info("[crawler] mock 模式:使用内置样例数据 %d 条", len(MOCK_NEWS))
        return list(MOCK_NEWS), {k: "mock" for k in FETCHERS}

    if requests is None:
        raise RuntimeError("实时爬取需要 requests 库,请先 pip install requests,或用 --mock 跑通链路")

    all_items, status = [], {}
    for key, fn in FETCHERS.items():
        display = MEDIA_PROFILES[key]["display"]
        try:
            items = fn()
            all_items.extend(items)
            status[key] = "ok(%d)" % len(items)
            log.info("[crawler] %s 抓取成功: %d 条", display, len(items))
        except Exception as e:
            status[key] = "fail"
            log.warning("[crawler] %s 抓取失败: %s", display, e)
    return all_items, status
