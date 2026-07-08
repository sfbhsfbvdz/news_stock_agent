# -*- coding: utf-8 -*-
"""抖音热榜平台能力。"""
from .base import PlatformAgent, NewsItem, http_json


class DouyinAgent(PlatformAgent):
    key = "douyin"
    MOCK = [
        ("萝卜快跑自动驾驶订单量创新高", 4, 1100000),
        ("AI手机新功能演示刷屏", 8, 760000),
    ]

    def fetch_hot(self):
        data = http_json("https://www.iesdouyin.com/web/api/v2/hotsearch/billboard/word/")
        items = []
        for i, entry in enumerate(data.get("word_list", []), 1):
            word = entry.get("word", "").strip()
            if not word:
                continue
            items.append(NewsItem(
                source=self.key, title=word, rank=i,
                heat=float(entry.get("hot_value", 0)),
                url="https://www.douyin.com/search/" + word,
            ))
        return items
