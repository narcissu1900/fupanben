from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import config
from .db import init_db
from .routers import ai, auth, records, stats


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title="复盘本 · A 股学习错题本", lifespan=lifespan)

app.mount("/static", StaticFiles(directory=str(config.STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(config.TEMPLATES_DIR))

app.include_router(auth.router)
app.include_router(records.router)
app.include_router(stats.router)
app.include_router(ai.router)


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/")
def home_page(request: Request):
    return templates.TemplateResponse(request=request, name="home.html")


@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")


@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")


@app.get("/records")
def records_page(request: Request):
    return templates.TemplateResponse(request=request, name="records.html")


@app.get("/records/new")
def record_new_page(request: Request):
    return templates.TemplateResponse(
        request=request, name="record_form.html", context={"record_id": None}
    )


@app.get("/records/{record_id}")
def record_detail_page(request: Request, record_id: int):
    return templates.TemplateResponse(
        request=request, name="record_detail.html", context={"record_id": record_id}
    )


@app.get("/records/{record_id}/edit")
def record_edit_page(request: Request, record_id: int):
    return templates.TemplateResponse(
        request=request, name="record_form.html", context={"record_id": record_id}
    )


@app.get("/stats")
def stats_page(request: Request):
    return templates.TemplateResponse(request=request, name="stats.html")


@app.get("/profile")
def profile_page(request: Request):
    return templates.TemplateResponse(request=request, name="profile.html")


@app.get("/financials")
def financials_page(request: Request):
    return templates.TemplateResponse(request=request, name="financials.html")


@app.get("/market")
def market_page(request: Request):
    return templates.TemplateResponse(request=request, name="market.html")
