# -*- coding: utf-8 -*-
"""平台注册表:每个平台一个独立可调用的能力模块。"""
from .weibo import WeiboAgent
from .bilibili import BilibiliAgent
from .douyin import DouyinAgent
from .instagram import InstagramAgent
from .twitter import TwitterAgent
from .facebook import FacebookAgent
from .tiktok import TiktokAgent
from .news_media import BaiduAgent, WallstreetcnAgent, Kr36Agent, ItHomeAgent

PLATFORM_REGISTRY = {cls.key: cls for cls in [
    WeiboAgent, BilibiliAgent, DouyinAgent,
    InstagramAgent, TwitterAgent, FacebookAgent, TiktokAgent,
    BaiduAgent, WallstreetcnAgent, Kr36Agent, ItHomeAgent,
]}


def get_platform(key, credentials=None):
    """按名字拿单个平台能力实例(单独调用入口)。"""
    if key not in PLATFORM_REGISTRY:
        raise KeyError("未知平台 %s,可选: %s" % (key, "/".join(PLATFORM_REGISTRY)))
    return PLATFORM_REGISTRY[key](credentials=credentials)


def all_platform_keys():
    return list(PLATFORM_REGISTRY)
