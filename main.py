from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from palette import DEFAULT_BASE, DEFAULT_MODE, MODES, create_palette

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Колорит", version="0.1.0")
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static",
)
templates = Jinja2Templates(directory=BASE_DIR / "templates")


def render_page(
    request: Request,
    base: str = DEFAULT_BASE,
    mode: str = DEFAULT_MODE,
) -> HTMLResponse:
    error = None
    status_code = 200
    try:
        palette = create_palette(base, mode)
    except ValueError as exception:
        error = str(exception)
        status_code = 422
        palette = create_palette(DEFAULT_BASE, DEFAULT_MODE)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "palette": palette,
            "modes": MODES,
            "error": error,
        },
        status_code=status_code,
    )


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def index(request: Request) -> HTMLResponse:
    return render_page(request)


@app.get("/palette", response_class=HTMLResponse, include_in_schema=False)
def palette_page(
    request: Request,
    base: str = DEFAULT_BASE,
    mode: str = DEFAULT_MODE,
) -> HTMLResponse:
    return render_page(request, base=base, mode=mode)


@app.get("/api/palette")
def palette_api(base: str = DEFAULT_BASE, mode: str = DEFAULT_MODE) -> dict:
    try:
        palette = create_palette(base, mode)
    except ValueError as exception:
        raise HTTPException(status_code=422, detail=str(exception)) from exception
    return asdict(palette)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
