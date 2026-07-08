# -*- coding: utf-8 -*-
"""B站热门平台能力。"""
from .base import PlatformAgent, NewsItem, http_json


class BilibiliAgent(PlatformAgent):
    key = "bilibili"
    MOCK = [
        ("实测国产大模型写代码 结果超预期", 2, 890000),
        ("人形机器人量产线探秘", 7, 450000),
    ]

    def fetch_hot(self):
        data = http_json("https://api.bilibili.com/x/web-interface/popular?ps=30")
        items = []
        for i, entry in enumerate(data.get("data", {}).get("list", []), 1):
            title = entry.get("title", "").strip()
            if not title:
                continue
            stat = entry.get("stat", {})
            items.append(NewsItem(
                source=self.key, title=title, rank=i,
                heat=float(stat.get("view", 0)),
                url=entry.get("short_link_v2") or entry.get("uri", ""),
            ))
        return items
