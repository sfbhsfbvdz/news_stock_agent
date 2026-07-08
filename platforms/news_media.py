# -*- coding: utf-8 -*-
"""资讯媒体平台能力:百度热搜 / 华尔街见闻 / 36氪 / IT之家。"""
import re

from .base import PlatformAgent, NewsItem, http_json, http_text


class BaiduAgent(PlatformAgent):
    key = "baidu"
    MOCK = [("国产大模型集体降价 应用加速落地", 2, 880000)]

    def fetch_hot(self):
        data = http_json("https://top.baidu.com/api/board?platform=wise&tab=realtime")
        cards = data.get("data", {}).get("cards", [])
        content = cards[0].get("content", []) if cards else []
        items = []
        for i, entry in enumerate(content, 1):
            title = entry.get("word") or entry.get("query", "")
            if not title:
                continue
            items.append(NewsItem(
                source=self.key, title=title.strip(), rank=i,
                heat=float(entry.get("hotScore", 0)), url=entry.get("url", ""),
            ))
        return items


class WallstreetcnAgent(PlatformAgent):
    key = "wallstreetcn"
    MOCK = [
        ("台积电月度营收超预期 AI芯片需求强劲", 1, 95),
        ("美国拟扩大半导体出口禁令范围", 3, 90),
    ]

    def fetch_hot(self):
        data = http_json(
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
                source=self.key, title=title[:120], rank=i,
                heat=float(entry.get("score", 0)), url=entry.get("uri", ""),
            ))
        return items


class Kr36Agent(PlatformAgent):
    key = "kr36"
    MOCK = [("人形机器人公司完成新一轮融资 加速量产", 4, 0)]

    def fetch_hot(self):
        data = http_json(
            "https://gateway.36kr.com/api/mis/nav/newsflash/flow", method="POST",
            headers={"Content-Type": "application/json"},
            json={"partner_id": "web",
                  "param": {"pageSize": 30, "pageEvent": 0, "siteId": 1, "platformId": 2}},
        )
        items = []
        for i, entry in enumerate(data.get("data", {}).get("itemList", []), 1):
            title = entry.get("templateMaterial", {}).get("widgetTitle", "").strip()
            if not title:
                continue
            items.append(NewsItem(
                source=self.key, title=title, rank=i,
                url="https://36kr.com/newsflashes/" + str(entry.get("itemId", "")),
            ))
        return items


class ItHomeAgent(PlatformAgent):
    key = "ithome"
    MOCK = [
        ("苹果AI手机功能升级 iPhone销量增长", 6, 0),
        ("多地数据中心液冷改造项目中标结果公布", 9, 0),
    ]

    def fetch_hot(self):
        text = http_text("https://www.ithome.com/rss/")
        titles = re.findall(r"<title><!\[CDATA\[(.*?)\]\]></title>", text)
        links = re.findall(r"<link>(https://www\.ithome\.com/.*?)</link>", text)
        items = []
        for i, title in enumerate(titles[1:31], 1):  # 第一个 title 是频道名
            items.append(NewsItem(
                source=self.key, title=title.strip(), rank=i,
                url=links[i - 1] if i - 1 < len(links) else "",
            ))
        return items
