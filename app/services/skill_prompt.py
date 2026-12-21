"""读取「股票中长期趋势研判」skill 的 SKILL.md 与数据口径参考，供各 AI 功能复用。"""
from functools import lru_cache
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent / "skills" / "analyze-stock-trend"


@lru_cache(maxsize=1)
def skill_text() -> str:
    return (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")


@lru_cache(maxsize=1)
def metrics_text() -> str:
    return (SKILL_DIR / "references" / "metrics.md").read_text(encoding="utf-8")
