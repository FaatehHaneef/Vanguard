"""GET /observability: model calls, failures and latency (vanguard.observability)."""

from fastapi import APIRouter, Depends, Query

from vanguard import observability
from vanguard.deps import get_store
from vanguard.settings import Settings, get_settings
from vanguard.store import RunStore

router = APIRouter(tags=["observability"])


@router.get("/observability")
def get_observability(
    hours: float = Query(24, gt=0, le=24 * 60),
    store: RunStore = Depends(get_store),
    settings: Settings = Depends(get_settings),
) -> observability.Observability:
    """Calls, invalid outputs, latency, tokens and cost per model and prompt version, the
    runs that failed, and the most recent failures, over the last `hours`."""
    return observability.summary(
        store,
        hours,
        price_in_per_mtok=settings.price_in_per_mtok,
        price_out_per_mtok=settings.price_out_per_mtok,
    )
