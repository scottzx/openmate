"""DingTalk integration API routes."""

from fastapi import APIRouter, Depends

from openmate.api.deps import get_dingtalk_manager
from openmate.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/status")
async def get_status(dingtalk=Depends(get_dingtalk_manager)):
    """
    Get DingTalk connection status.

    Returns:
        Status information about DingTalk integration
    """
    return {
        "enabled": dingtalk is not None,
        "connected": dingtalk.client.is_connected if dingtalk else False,
    }


@router.post("/reconnect")
async def reconnect(dingtalk=Depends(get_dingtalk_manager)):
    """
    Force reconnect to DingTalk Stream.

    Returns:
        Reconnection result
    """
    if not dingtalk:
        return {"error": "DingTalk not initialized"}

    try:
        # Stop and restart
        await dingtalk.stop()
        await dingtalk.start()
        return {"status": "success", "message": "Reconnected to DingTalk"}
    except Exception as e:
        logger.error(f"Error reconnecting to DingTalk: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}
