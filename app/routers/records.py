from fastapi import APIRouter, Depends, HTTPException

from .. import schemas
from ..services.financials import normalize
from ..auth import get_current_user
from ..db import get_conn

router = APIRouter(prefix="/api", tags=["records"])


@router.get("/records")
def list_records(user=Depends(get_current_user), q: str = "", tag: str = ""):
    conn = get_conn()
    sql = "SELECT * FROM records WHERE user_id = ?"
    args = [user["id"]]
    if q:
        sql += " AND (symbol LIKE ? OR name LIKE ? OR thesis LIKE ?)"
        like = f"%{q}%"
        args += [like, like, like]
    if tag:
        sql += " AND (stage = ? OR reason = ? OR emotion = ?)"
        args += [tag, tag, tag]
    sql += " ORDER BY decision_date DESC, id DESC LIMIT 200"
    rows = conn.execute(sql, args).fetchall()
    conn.close()
    return {"items": [dict(r) for r in rows]}


@router.post("/records")
def create_record(data: schemas.RecordIn, user=Depends(get_current_user)):
    normalize(data.symbol)
    conn = get_conn()
    cur = conn.execute(
        """INSERT INTO records
           (user_id, symbol, name, mode, decision_date, thesis, action, stage, reason, emotion, lesson)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user["id"],
            data.symbol.strip().upper(),
            data.name.strip(),
            data.mode,
            data.decision_date,
            data.thesis,
            data.action,
            data.stage,
            data.reason,
            data.emotion,
            data.lesson,
        ),
    )
    conn.commit()
    rid = cur.lastrowid
    row = conn.execute("SELECT * FROM records WHERE id = ?", (rid,)).fetchone()
    conn.close()
    return dict(row)


@router.get("/records/{record_id}")
def get_record(record_id: int, user=Depends(get_current_user)):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM records WHERE id = ? AND user_id = ?", (record_id, user["id"])
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="记录不存在")
    return dict(row)


@router.put("/records/{record_id}")
def update_record(record_id: int, data: schemas.RecordIn, user=Depends(get_current_user)):
    normalize(data.symbol)
    conn = get_conn()
    row = conn.execute(
        "SELECT id FROM records WHERE id = ? AND user_id = ?", (record_id, user["id"])
    ).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="记录不存在")
    conn.execute(
        """UPDATE records SET symbol=?, name=?, mode=?, decision_date=?, thesis=?,
           action=?, stage=?, reason=?, emotion=?, lesson=?,
           updated_at=datetime('now','localtime') WHERE id=?""",
        (
            data.symbol.strip().upper(),
            data.name.strip(),
            data.mode,
            data.decision_date,
            data.thesis,
            data.action,
            data.stage,
            data.reason,
            data.emotion,
            data.lesson,
            record_id,
        ),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM records WHERE id = ?", (record_id,)).fetchone()
    conn.close()
    return dict(row)


@router.delete("/records/{record_id}")
def delete_record(record_id: int, user=Depends(get_current_user)):
    conn = get_conn()
    cur = conn.execute("DELETE FROM records WHERE id = ? AND user_id = ?", (record_id, user["id"]))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="记录不存在")
    return {"ok": True}


@router.get("/checklist")
def list_checklist(user=Depends(get_current_user)):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM checklist_items WHERE user_id = ? ORDER BY id DESC", (user["id"],)
    ).fetchall()
    conn.close()
    return {"items": [dict(r) for r in rows]}


@router.post("/checklist")
def add_checklist(data: schemas.ChecklistIn, user=Depends(get_current_user)):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO checklist_items (user_id, text) VALUES (?, ?)", (user["id"], data.text.strip())
    )
    conn.commit()
    row = conn.execute("SELECT * FROM checklist_items WHERE id = ?", (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.delete("/checklist/{item_id}")
def delete_checklist(item_id: int, user=Depends(get_current_user)):
    conn = get_conn()
    cur = conn.execute(
        "DELETE FROM checklist_items WHERE id = ? AND user_id = ?", (item_id, user["id"])
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="检查项不存在")
    return {"ok": True}
