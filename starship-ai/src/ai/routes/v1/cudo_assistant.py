#  Copyright (c) 2025 Nokia - Nokia Proprietary Internal Use Only - All Rights Reserved.
from fastapi import APIRouter, HTTPException, status

from ai import LOG
from ai.agents.athena_cudo_agent import AthenaCuDoClient
from ai.models.v1.cudochat import CudoChatRequest
from ai.routes.v1.common import COMMON_ERRORS, TimedRoute
from ai.websocket_manager import websocket_manager

router = APIRouter(route_class=TimedRoute)

# common tags
tags = ['CUDO Assistant']
tag_metadata = {
    'name': 'CUDO Assistant',
    'description': 'AI CUDO Assistant APIs.'
}


@router.post(
    "/cudo/chat",
    tags=tags,
    operation_id="CuDoChat",
    summary="CuDochat endpoint",
    description="Accepts user input and returns an AI-generated text response.",
    responses={
        **COMMON_ERRORS,
        status.HTTP_200_OK: {
            'model': str,
            'description': 'CuDo chat text response returned'
        }
    },
)
async def cudo_chat(req: CudoChatRequest) -> str:
    try:
        # Log incoming input
        LOG.info(f"Received CUDO chat input: {req.input}")

        # Try WebSocket communication first (preferred method)
        if websocket_manager.active_connections:
            LOG.info("Using WebSocket client for LLM processing")
            ws_response = await websocket_manager.send_llm_request(req.input)

            if ws_response.get("status") == "success" or ws_response.get("type") == "llm_response":
                content = websocket_manager._extract_content_from_response(ws_response)

                if content and content.strip():
                    LOG.info("WebSocket LLM response received successfully")
                    return content.strip()
                else:
                    LOG.warning("WebSocket response received but no content found")
            elif ws_response.get("status") == "timeout":
                LOG.warning("WebSocket LLM request timed out, falling back to direct client")
            else:
                error_msg = ws_response.get('error', 'Unknown error')
                LOG.warning(f"WebSocket LLM request failed: {error_msg}")
        else:
            LOG.info("No WebSocket clients connected, using direct LLM client")

        # Fallback to direct AthenaCuDoClient (original method)
        LOG.info("Using direct AthenaCuDoClient as fallback")
        client = AthenaCuDoClient()
        response = client.send_message(req.input)
        if not response:
            raise HTTPException(
                status_code=502,
                detail="Both WebSocket and direct AI service returned no response"
            )

        content = client.extract_content(response)
        LOG.info("Direct client response received successfully")

        return content
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        LOG.error(f"Error in cudo_chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))
