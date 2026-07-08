# -*- coding: utf-8 -*-
"""Instagram 热门平台能力 —— 需 Graph API 凭据,当前留接口。

接入方式:Instagram Graph API(hashtag search / top media),
credentials 传 {"access_token": "..."},实现 fetch_hot 即接通实时链路。
"""
from .base import PlatformAgent, NewsItem


class InstagramAgent(PlatformAgent):
    key = "instagram"
    requires_credentials = True
    MOCK = [
        ("AI glasses unboxing goes viral, Apple AR hype", 3, 90000),
    ]

    def fetch_hot(self):
        raise NotImplementedError(
            "Instagram Graph API 接口已预留:配置 access_token 后在此实现热门内容拉取")
