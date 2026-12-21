from fastapi import APIRouter, Depends, HTTPException

from .. import schemas
from ..auth import create_token, get_current_user, hash_password, verify_password
from ..db import get_conn

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register")
def register(data: schemas.RegisterIn):
    username = data.username.strip()
    if not (2 <= len(username) <= 20) or len(data.password) < 6:
        raise HTTPException(status_code=400, detail="用户名2-20字符，密码至少6位")
    conn = get_conn()
    if conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="用户名已存在")
    conn.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        (username, hash_password(data.password)),
    )
    conn.commit()
    conn.close()
    return {"ok": True}


@router.post("/login", response_model=schemas.TokenOut)
def login(data: schemas.LoginIn):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (data.username.strip(),)).fetchone()
    conn.close()
    if row is None or not verify_password(data.password, row["password_hash"]):
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    return {"token": create_token(row["id"]), "username": row["username"]}


@router.get("/me", response_model=schemas.UserOut)
def me(user=Depends(get_current_user)):
    return user


@router.patch("/me")
def update_me(data: schemas.MeUpdate, user=Depends(get_current_user)):
    conn = get_conn()
    conn.execute(
        "UPDATE users SET mode = ?, learning_goal = ? WHERE id = ?",
        (data.mode, data.learning_goal.strip(), user["id"]),
    )
    conn.commit()
    conn.close()
    return {"ok": True}
