import json

from fastapi import APIRouter, Depends

from .. import schemas
from ..auth import get_current_user
from ..db import get_conn
from ..services import market_index
from ..services.ai_service import generate_weekly_report
from ..services.financials import analyze, search

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/weekly-report")
def weekly_report(user=Depends(get_current_user)):
    report = generate_weekly_report(user["id"])
    conn = get_conn()
    conn.execute(
        "INSERT INTO ai_reports (user_id, week_start, content) VALUES (?, date('now','-7 day'), ?)",
        (user["id"], json.dumps(report, ensure_ascii=False)),
    )
    conn.commit()
    conn.close()
    return report


@router.get("/financials/{symbol}")
def financial_reports(symbol: str, user=Depends(get_current_user)):
    return search(symbol)


@router.post("/financials/{symbol}")
def financial_analysis(symbol: str, user=Depends(get_current_user)):
    return analyze(symbol)


@router.post("/market-analysis")
def market_analysis(data: schemas.MarketAnalysisIn, user=Depends(get_current_user)):
    return market_index.analyze(data.symbol, data.days)
