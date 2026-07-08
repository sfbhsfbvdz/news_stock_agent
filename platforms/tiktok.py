# -*- coding: utf-8 -*-
"""TikTok 热门平台能力 —— 需官方 API 凭据,当前留接口。

接入方式:TikTok Research/Display API(trending videos / hashtags),
credentials 传 {"client_key": "...", "client_secret": "..."},实现 fetch_hot 即接通。
"""
from .base import PlatformAgent, NewsItem


class TiktokAgent(PlatformAgent):
    key = "tiktok"
    requires_credentials = True
    MOCK = [
        ("Humanoid robot demo surges on TikTok", 2, 210000),
    ]

    def fetch_hot(self):
        raise NotImplementedError(
            "TikTok API 接口已预留:配置 client_key/secret 后在此实现 trending 拉取")
