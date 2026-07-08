# -*- coding: utf-8 -*-
"""平台能力基类:每个主流媒体平台一个子类,可单独调用。

单平台调用流程(PlatformAgent.run):
    fetch_hot()/mock → analyzer.analyze → aggregate_by_industry → build_advice
返回该平台自己的 section(基本面推荐 + 投资建议),供单平台报告和综合报告共用。
"""
import logging
import time
from dataclasses import dataclass, asdict, field

try:
    import requests
except ImportError:  # mock 模式不依赖 requests,实时爬取才需要
    requests = None

from config import PLATFORM_PROFILES

log = logging.getLogger("platform")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
    ),
}
TIMEOUT = 10


@dataclass
class NewsItem:
    source: str          # 平台 key,见 config.PLATFORM_PROFILES
    title: str           # 热搜/热帖标题
    url: str = ""        # 原文链接
    rank: int = 0        # 榜单排名(1 为最热)
    heat: float = 0.0    # 热度值(各平台口径不同,分析时做归一化)
    ts: float = field(default_factory=time.time)

    def to_dict(self):
        return asdict(self)


def http_json(url, method="GET", **kw):
    if requests is None:
        raise RuntimeError("实时爬取需要 requests 库,请先 pip install requests,或用 --mock")
    headers = {**HEADERS, **kw.pop("headers", {})}
    resp = requests.request(method, url, headers=headers, timeout=TIMEOUT, **kw)
    resp.raise_for_status()
    return resp.json()


def http_text(url, **kw):
    if requests is None:
        raise RuntimeError("实时爬取需要 requests 库,请先 pip install requests,或用 --mock")
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT, **kw)
    resp.raise_for_status()
    return resp.text


class PlatformAgent:
    """平台能力基类。子类必须设 key,并实现 fetch_hot() 与 MOCK 数据。

    requires_credentials=True 的平台(Ins/Twitter/FB/TikTok 等)当前只留接口:
    实时模式下报"未接入",mock 模式可跑通;接入官方 API 后填 credentials 即可。
    """
    key = ""
    requires_credentials = False
    MOCK = []  # list[tuple(title, rank, heat)]

    def __init__(self, credentials=None):
        self.credentials = credentials
        prof = PLATFORM_PROFILES[self.key]
        self.display = prof["display"]
        self.weight = prof["weight"]
        self.kind = prof["kind"]

    # -- 子类实现:实时抓取,返回 list[NewsItem] ------------------------------
    def fetch_hot(self):
        raise NotImplementedError

    def mock_items(self):
        return [NewsItem(self.key, t, rank=r, heat=h) for t, r, h in self.MOCK]

    def get_news(self, mock=False):
        """统一取数入口,返回 (news, status)。"""
        if mock:
            items = self.mock_items()
            log.info("[%s] mock 数据 %d 条", self.key, len(items))
            return items, "mock(%d)" % len(items)
        if self.requires_credentials and not self.credentials:
            log.warning("[%s] 未配置 API 凭据,跳过(接口已预留)", self.key)
            return [], "未接入(需API凭据,接口已预留)"
        try:
            items = self.fetch_hot()
            log.info("[%s] 抓取成功 %d 条", self.key, len(items))
            return items, "ok(%d)" % len(items)
        except Exception as e:
            log.warning("[%s] 抓取失败: %s", self.key, e)
            return [], "fail"

    def run(self, mock=False, ai_client=None):
        """单平台完整链路:取数 → 分析 → 该平台的基本面推荐+投资建议。"""
        from analyzer import analyze, aggregate_by_industry
        from advisor import build_advice
        news, status = self.get_news(mock=mock)
        analyzed = analyze(news, ai_client=ai_client) if news else []
        agg = aggregate_by_industry(analyzed)
        advice = build_advice(agg)
        log.info("[%s] 分析完成: 新闻%d条 命中%d条 行业%d个",
                 self.key, len(news), len(analyzed), len(agg))
        return {
            "platform": self.key,
            "display": self.display,
            "kind": self.kind,
            "weight": self.weight,
            "status": status,
            "news": [n.to_dict() for n in news],
            "analyzed": analyzed,
            "industry_agg": agg,
            "advice": advice,
        }
