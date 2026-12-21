import json
from collections import Counter
from datetime import datetime, timedelta

import requests

from .. import config
from ..db import get_conn

SYSTEM_PROMPT = """你是投资学习复盘助手。只根据用户提供的复盘记录，总结行为模式并提出复盘问题。
严格要求：
1. 禁止预测涨跌、推荐股票、给出买卖点或目标价；
2. 不输出记录之外的任何结论；
3. 输出 JSON：{"summary": "...", "patterns": ["..."], "questions": ["..."]}
4. 记录不足 3 条时，summary 说明数据不足。"""


def build_records_text(records):
    lines = []
    for r in records:
        lines.append(
            f"{r['decision_date']} {r['symbol']} {r['name']} | 环节:{r['stage']} "
            f"原因:{r['reason']} 情绪:{r['emotion']} | 理由:{r['thesis']} | 操作:{r['action']} | 改进:{r['lesson']}"
        )
    return "\n".join(lines)


def fallback_report(records):
    """没有配置 API key 或调用失败时，用本地统计生成降级报告。"""
    if not records:
        return {
            "summary": "最近 30 天还没有复盘记录，先记几笔吧。",
            "patterns": [],
            "questions": [
                "这次操作前，我写下入场理由和退出条件了吗？",
                "这次决策里，情绪起了多大作用？",
                "下次遇到同样场景，我的检查清单是什么？",
            ],
        }
    reasons = Counter(r["reason"] for r in records if r["reason"])
    top = reasons.most_common(3)
    patterns = [f"“{k}”出现 {v} 次" for k, v in top] if top else ["暂无明确模式"]
    summary = f"共 {len(records)} 条记录。" + (
        "高频原因：" + "、".join(patterns) + "。" if patterns else ""
    )
    return {
        "summary": summary,
        "patterns": patterns,
        "questions": [
            "这次操作前，我写下入场理由和退出条件了吗？",
            "这次决策里，情绪起了多大作用？",
            "下次遇到同样场景，我的检查清单是什么？",
        ],
    }


def generate_weekly_report(user_id: int) -> dict:
    conn = get_conn()
    since = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    rows = conn.execute(
        "SELECT * FROM records WHERE user_id = ? AND decision_date >= ? ORDER BY decision_date DESC",
        (user_id, since),
    ).fetchall()
    conn.close()
    records = [dict(r) for r in rows]

    if not config.DEEPSEEK_API_KEY:
        return fallback_report(records)

    try:
        resp = requests.post(
            f"{config.DEEPSEEK_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {config.DEEPSEEK_API_KEY}"},
            json={
                "model": config.DEEPSEEK_MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"用户的复盘记录：\n{build_records_text(records)}"},
                ],
                "temperature": 0.3,
                "response_format": {"type": "json_object"},
            },
            timeout=30,
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        return json.loads(content)
    except Exception:
        return fallback_report(records)
