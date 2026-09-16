from fastapi import APIRouter

from app.locations import GOVERNORATES

router = APIRouter(prefix="/api/locations", tags=["locations"])


@router.get("")
def list_locations():
    """Single source of truth for the governorate -> city/area hierarchy, so the
    frontend never hardcodes or duplicates this list across components."""
    return {"governorates": GOVERNORATES}
