# -*- coding: utf-8 -*-
"""Twitter(X) 趋势平台能力 —— 需官方 API 凭据,当前留接口。

接入方式:X API v2 GET /2/trends/by/woeid/{woeid}(或 usage 对应端点),
credentials 传 {"bearer_token": "..."},实现 fetch_hot 即接通实时链路。
"""
from .base import PlatformAgent, NewsItem


class TwitterAgent(PlatformAgent):
    key = "twitter"
    requires_credentials = True
    MOCK = [
        ("NVIDIA new GPU launch, record datacenter demand", 1, 320000),
        ("OpenAI announces breakthrough model partnership", 2, 280000),
        ("Chip export ban probe expands", 6, 150000),
    ]

    def fetch_hot(self):
        raise NotImplementedError(
            "Twitter(X) API 接口已预留:配置 bearer_token 后在此实现 trends 拉取")
