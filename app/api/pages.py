from fastapi import APIRouter
from fastapi.responses import HTMLResponse
import os

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def get_frontend():
    """Serve the main frontend page"""
    html_path = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "index.html")
    with open(html_path, "r") as f:
        content = f.read()
    return HTMLResponse(content=content)