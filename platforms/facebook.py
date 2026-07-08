# -*- coding: utf-8 -*-
"""Facebook 热门平台能力 —— 需 Graph API 凭据,当前留接口。

接入方式:Facebook Graph API(page/public content 搜索),
credentials 传 {"access_token": "..."},实现 fetch_hot 即接通实时链路。
"""
from .base import PlatformAgent, NewsItem


class FacebookAgent(PlatformAgent):
    key = "facebook"
    requires_credentials = True
    MOCK = [
        ("Meta datacenter expansion partnership announced", 5, 60000),
    ]

    def fetch_hot(self):
        raise NotImplementedError(
            "Facebook Graph API 接口已预留:配置 access_token 后在此实现热门内容拉取")
