# -*- coding: utf-8 -*-
"""个人账号内容分析接口(预留)。

后续能力:指定平台 + 账号(如 twitter:elonmusk、weibo:某财经大V),
拉取其近期发帖 → 分析观点倾向 → 输出对行业/个股的影响信号,
并可并入综合报告(作为独立的"关注账号"信号源)。

接入步骤:
1. 实现 fetch_posts():按平台调对应 API 拉取账号近期内容
2. 复用 analyzer.analyze() 做行业+情绪打分(或 AIModelClient)
3. main.py 传 --accounts platform:account_id[,platform:account_id...]
"""
import logging

log = logging.getLogger("account")


class AccountWatcher:
    """账号级内容分析(占位)。"""

    def __init__(self, accounts=None, credentials=None):
        # accounts: [("twitter", "elonmusk"), ("weibo", "xxx")]
        self.accounts = accounts or []
        self.credentials = credentials or {}

    def fetch_posts(self, platform, account_id, limit=20):
        raise NotImplementedError(
            "账号内容拉取接口已预留:%s:%s(实现后返回 NewsItem 列表)" % (platform, account_id))

    def analyze_accounts(self, ai_client=None):
        """遍历关注账号,逐个分析;当前全部返回'未接入'占位结果。"""
        results = []
        for platform, account_id in self.accounts:
            log.warning("[account] %s:%s 账号分析接口尚未接入,跳过(接口已预留)",
                        platform, account_id)
            results.append({
                "platform": platform,
                "account": account_id,
                "status": "未接入(接口已预留)",
                "analyzed": [],
            })
        return results


def parse_accounts_arg(arg):
    """解析 --accounts 'twitter:elonmusk,weibo:xxx' → [(platform, id), ...]"""
    pairs = []
    for token in (arg or "").split(","):
        token = token.strip()
        if not token:
            continue
        if ":" not in token:
            raise ValueError("账号格式应为 platform:account_id,收到: %s" % token)
        platform, account_id = token.split(":", 1)
        pairs.append((platform.strip(), account_id.strip()))
    return pairs
