# -*- coding: utf-8 -*-
"""微博热搜平台能力。"""
from .base import PlatformAgent, NewsItem, http_json


class WeiboAgent(PlatformAgent):
    key = "weibo"
    MOCK = [
        ("英伟达发布新一代GPU 算力再突破", 1, 2950000),
        ("国产大模型DeepSeek新版本开源", 3, 1600000),
        ("某大厂宣布裁员", 5, 1200000),
    ]

    def fetch_hot(self):
        data = http_json("https://weibo.com/ajax/side/hotSearch")
        items = []
        for i, entry in enumerate(data.get("data", {}).get("realtime", []), 1):
            word = entry.get("word", "").strip()
            if not word:
                continue
            items.append(NewsItem(
                source=self.key, title=word, rank=i,
                heat=float(entry.get("num", 0)),
                url="https://s.weibo.com/weibo?q=%23" + word + "%23",
            ))
        return items
