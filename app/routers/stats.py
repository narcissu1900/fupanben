from fastapi import APIRouter, Depends

from ..auth import get_current_user
from ..db import get_conn

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/overview")
def overview(user=Depends(get_current_user)):
    conn = get_conn()
    uid = user["id"]

    def count(sql, args=(uid,)):
        return conn.execute(sql, args).fetchone()["c"]

    total = count("SELECT COUNT(*) c FROM records WHERE user_id = ?")
    month = count(
        "SELECT COUNT(*) c FROM records WHERE user_id = ? AND decision_date >= date('now','-30 day')"
    )
    stages = [
        dict(r)
        for r in conn.execute(
            "SELECT stage name, COUNT(*) value FROM records WHERE user_id = ? AND stage != '' "
            "GROUP BY stage ORDER BY value DESC",
            (uid,),
        ).fetchall()
    ]
    reasons = [
        dict(r)
        for r in conn.execute(
            "SELECT reason name, COUNT(*) value FROM records WHERE user_id = ? AND reason != '' "
            "GROUP BY reason ORDER BY value DESC",
            (uid,),
        ).fetchall()
    ]
    emotions = [
        dict(r)
        for r in conn.execute(
            "SELECT emotion name, COUNT(*) value FROM records WHERE user_id = ? AND emotion != '' "
            "GROUP BY emotion ORDER BY value DESC",
            (uid,),
        ).fetchall()
    ]
    trend = [
        dict(r)
        for r in conn.execute(
            "SELECT substr(decision_date, 1, 7) name, COUNT(*) value FROM records "
            "WHERE user_id = ? GROUP BY name ORDER BY name",
            (uid,),
        ).fetchall()
    ]
    checklist = count("SELECT COUNT(*) c FROM checklist_items WHERE user_id = ? AND active = 1")
    conn.close()
    return {
        "total": total,
        "month": month,
        "stages": stages,
        "reasons": reasons,
        "emotions": emotions,
        "trend": trend,
        "checklist": checklist,
    }
