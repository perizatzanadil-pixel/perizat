"""UniLib REST API кіру нүктесі.

Іске қосу (жобаның түбірлік қалтасынан):
    uvicorn api.main:app --reload --port 8001
Құжаттама: http://127.0.0.1:8001/api/docs (Swagger UI), /api/redoc (ReDoc)
"""
from pathlib import Path

from . import django_setup  # noqa: F401  — Django ORM модельдерді импорттаудан бұрын бапталуы керек

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html, get_swagger_ui_oauth2_redirect_html
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from .routers import auth, catalog, librarian, reservations

app = FastAPI(
    title="UniLib API",
    version="1.0.0",
    description="Университет кітапханасында кітап брондау жүйесінің REST API-і. "
                "Django веб-қосымшасымен бір дерекқорды және бір бизнес-логиканы пайдаланады.\n\n"
                "**Кіру:** «Authorize» батырмасын басып, демо-аккаунттың email-і мен құпиясөзін енгізіңіз "
                "(мысалы, `student@unilib.kz` / `Stud2026!`).",
    docs_url=None, redoc_url=None, openapi_url="/api/openapi.json",
)
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
                   allow_methods=["*"], allow_headers=["*"])

# Swagger UI мен ReDoc файлдары жобаның ішінде: құжаттама интернетсіз де ашылады
app.mount("/api/static", StaticFiles(directory=Path(__file__).parent / "static"), name="api-static")

for r in (auth.router, catalog.router, reservations.router, reservations.notifications_router, librarian.router, librarian.admin_router):
    app.include_router(r, prefix="/api")


@app.get("/api/docs", include_in_schema=False)
def swagger_ui():
    return get_swagger_ui_html(openapi_url=app.openapi_url, title="UniLib API — Swagger UI",
                               oauth2_redirect_url="/api/docs/oauth2-redirect",
                               swagger_js_url="/api/static/swagger-ui-bundle.js",
                               swagger_css_url="/api/static/swagger-ui.css",
                               swagger_ui_parameters={"persistAuthorization": True})


@app.get("/api/docs/oauth2-redirect", include_in_schema=False)
def swagger_redirect():
    return get_swagger_ui_oauth2_redirect_html()


@app.get("/api/redoc", include_in_schema=False)
def redoc():
    return get_redoc_html(openapi_url=app.openapi_url, title="UniLib API — ReDoc",
                          redoc_js_url="/api/static/redoc.standalone.js", with_google_fonts=False)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/api/docs")


@app.get("/api/health", tags=["Қызмет"], summary="Сервис күйін тексеру")
def health():
    return {"status": "ok"}
