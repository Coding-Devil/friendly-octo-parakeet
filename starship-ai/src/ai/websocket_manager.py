#  Copyright (c) 2025 Nokia - Nokia Proprietary Internal Use Only - All Rights Reserved.
"""
WebSocket manager for Starship AI service integration.

This module provides WebSocket connection management and LLM request/response coordination.
"""

import asyncio
import json
import logging
import uuid
from datetime import datetime
from typing import Any, Dict, Set

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class StarshipWebSocketManager:
    """WebSocket manager integrated into Starship AI service."""

    def __init__(self, ping_interval: int = 30, ping_timeout: int = 10):
        self.active_connections: Set[WebSocket] = set()
        self.connection_info: Dict[WebSocket, Dict[str, Any]] = {}
        self.ping_interval = ping_interval
        self.ping_timeout = ping_timeout
        self.keepalive_tasks: Dict[WebSocket, asyncio.Task] = {}

        # LLM request/response tracking
        self.pending_llm_requests: Dict[str, Dict[str, Any]] = {}

    async def connect(self, websocket: WebSocket):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.add(websocket)

        # Store connection info
        client_info = {
            "connected_at": datetime.now().isoformat(),
            "client_id": f"client_{len(self.active_connections)}_{uuid.uuid4().hex[:8]}",
            "last_ping": None,
            "last_pong": None,
            "client_type": "llm_client"  # Identify as LLM processing client
        }
        self.connection_info[websocket] = client_info

        logger.info(
            f"LLM Client connected: {client_info['client_id']}. "
            f"Total connections: {len(self.active_connections)}"
        )

        # Start keepalive task for this connection
        keepalive_task = asyncio.create_task(self._keepalive_loop(websocket))
        self.keepalive_tasks[websocket] = keepalive_task

        # Send welcome message
        welcome_msg = {
            "type": "welcome",
            "message": "Connected to Starship AI WebSocket service",
            "timestamp": datetime.now().isoformat(),
            "client_count": len(self.active_connections),
            "client_id": client_info["client_id"]
        }
        await websocket.send_text(json.dumps(welcome_msg))

    async def _keepalive_loop(self, websocket: WebSocket):
        """Automatic keepalive loop using WebSocket ping/pong frames."""
        try:
            while websocket in self.active_connections:
                await asyncio.sleep(self.ping_interval)

                if websocket not in self.active_connections:
                    break

                try:
                    ping_msg = {
                        "type": "ping",
                        "timestamp": datetime.now().isoformat()
                    }
                    await websocket.send_text(json.dumps(ping_msg))
                    self.connection_info[websocket]["last_ping"] = datetime.now().isoformat()

                except Exception as e:
                    client_id = self.connection_info[websocket]['client_id']
                    logger.warning(f"Ping failed for {client_id}: {e}")
                    try:
                        await websocket.close(code=1000, reason="Ping failed")
                    except Exception:
                        pass
                    break

        except Exception as e:
            logger.error(f"Keepalive loop error: {e}")
        finally:
            if websocket in self.keepalive_tasks:
                del self.keepalive_tasks[websocket]

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        self.active_connections.discard(websocket)
        client_info = self.connection_info.pop(websocket, {})

        # Cancel keepalive task if it exists
        if websocket in self.keepalive_tasks:
            self.keepalive_tasks[websocket].cancel()
            del self.keepalive_tasks[websocket]

        logger.info(
            f"Client disconnected: {client_info.get('client_id', 'unknown')}. "
            f"Total connections: {len(self.active_connections)}"
        )

    async def send_llm_request(
        self, message: str, user_id: str = "4201337", timeout: int = 60
    ) -> Dict[str, Any]:
        """Send LLM request to connected client and wait for response.

        This replaces the direct AthenaCuDoClient call.
        """
        if not self.active_connections:
            return {"error": "No LLM clients connected", "status": "error"}

        # Generate unique chat_id for this request
        chat_id = str(uuid.uuid4())

        # Create LLM request message
        llm_message = {
            "type": "llm",
            "message": message,
            "user_id": user_id,
            "chat_id": chat_id,
            "timestamp": datetime.now().isoformat()
        }

        logger.info(f"Sending LLM request to client: {message[:100]}... (chat_id: {chat_id})")

        # Send to first available client
        client_websocket = next(iter(self.active_connections))
        await client_websocket.send_text(json.dumps(llm_message))

        # Store pending request
        self.pending_llm_requests[chat_id] = {
            "request": llm_message,
            "timestamp": datetime.now().isoformat(),
            "response": None
        }

        # Wait for response with timeout
        max_wait_time = timeout
        check_interval = 0.1
        elapsed_time = 0

        while elapsed_time < max_wait_time:
            # Check if we have a response
            if chat_id in self.pending_llm_requests:
                pending_req = self.pending_llm_requests[chat_id]
                if pending_req.get("response"):
                    response = pending_req["response"]
                    # Clean up
                    del self.pending_llm_requests[chat_id]
                    logger.info(f"Received LLM response for chat_id: {chat_id}")
                    return response

            await asyncio.sleep(check_interval)
            elapsed_time += check_interval

        # Timeout - clean up
        if chat_id in self.pending_llm_requests:
            del self.pending_llm_requests[chat_id]

        logger.warning(f"LLM request timeout for chat_id: {chat_id}")
        return {"error": "LLM request timeout", "status": "timeout"}

    async def handle_message(self, websocket: WebSocket, message: str):
        """Handle incoming WebSocket messages from clients."""
        try:
            data = json.loads(message)
            message_type = data.get("type", "unknown")

            logger.info(f"Received message type: {message_type}")

            if message_type == "pong":
                # Handle pong response
                self.connection_info[websocket]["last_pong"] = datetime.now().isoformat()

            elif message_type == "llm_response":
                # Handle LLM response from client
                chat_id = data.get("chat_id")

                if chat_id and chat_id in self.pending_llm_requests:
                    self.pending_llm_requests[chat_id]["response"] = data
                    logger.info(f"Stored LLM response for chat_id: {chat_id}")
                else:
                    logger.warning(f"Received LLM response for unknown chat_id: {chat_id}")

            elif message_type == "error":
                # Handle error from client
                chat_id = data.get("chat_id")
                if chat_id and chat_id in self.pending_llm_requests:
                    self.pending_llm_requests[chat_id]["response"] = data
                    error_msg = data.get('message')
                    logger.error(f"Received error from client for chat_id: {chat_id}: {error_msg}")

            else:
                logger.debug(f"Unhandled message type: {message_type}")

        except json.JSONDecodeError:
            logger.error("Invalid JSON format received from client")
        except Exception as e:
            logger.error(f"Error handling message: {e}")

    def get_stats(self) -> dict:
        """Get connection statistics."""
        return {
            "total_connections": len(self.active_connections),
            "pending_requests": len(self.pending_llm_requests),
            "connections": [
                {
                    "client_id": info["client_id"],
                    "connected_at": info["connected_at"],
                    "client_type": info.get("client_type", "unknown")
                }
                for info in self.connection_info.values()
            ]
        }

    def _extract_content_from_response(self, ws_response: Dict[str, Any]) -> str:
        """Extract content from WebSocket LLM response."""
        # Try multiple possible content fields
        content = (
            ws_response.get("content") or
            ws_response.get("response") or
            ws_response.get("message") or
            ws_response.get("text") or
            ""
        )

        # If content is still empty, check nested structures
        if not content and isinstance(ws_response, dict):
            # Check OpenAI format
            if "choices" in ws_response and len(ws_response["choices"]) > 0:
                choice = ws_response["choices"][0]
                content = choice.get("message", {}).get("content", "")
            # Check Athena API response format
            elif "response" in ws_response and isinstance(ws_response["response"], dict):
                athena_resp = ws_response["response"]
                if "choices" in athena_resp and len(athena_resp["choices"]) > 0:
                    choice = athena_resp["choices"][0]
                    content = choice.get("message", {}).get("content", "")
            # Check for direct data field
            elif "data" in ws_response:
                content = ws_response["data"]
            # Check for llm_response field
            elif "llm_response" in ws_response:
                llm_resp = ws_response["llm_response"]
                if isinstance(llm_resp, list) and len(llm_resp) > 0:
                    first_resp = llm_resp[0]
                    if isinstance(first_resp, dict) and "choices" in first_resp:
                        choices = first_resp["choices"]
                        if len(choices) > 0:
                            content = choices[0].get("message", {}).get("content", "")
                elif isinstance(llm_resp, dict):
                    content = llm_resp.get("content", "")
                else:
                    content = str(llm_resp)

        return content.strip() if content else ""


# Global WebSocket manager instance
websocket_manager = StarshipWebSocketManager()
