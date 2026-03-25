"""MIoT Spec query endpoints."""

from fastapi import APIRouter, HTTPException

from app.core.spec_manager import spec_manager
from app.db.engine import get_session
from app.models.miot import DeviceSpec

router = APIRouter(prefix="/api/specs", tags=["specs"])


@router.get("/{model:path}", response_model=DeviceSpec)
async def get_spec(model: str) -> DeviceSpec:
    """Get MIoT spec for a device model.

    Args:
        model: Device model string, e.g. "yeelink.light.strip2".
               Uses path parameter to allow dots in model name.
    """
    session = None
    try:
        async for s in get_session():
            session = s
            break
    except Exception:
        session = None

    spec = await spec_manager.get_spec(model, session=session)
    if spec is None:
        raise HTTPException(
            status_code=404,
            detail=f"Spec not found for model '{model}'",
        )
    return spec
