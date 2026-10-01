"""A2A HTTP Client encapsulating protocol transport and error mapping."""

import json
from typing import Any, Optional
import httpx

from backend.agents.coordinator.registry import AgentDescriptor
from backend.common.exceptions import (
    AgentUnavailable,
    AgentTimeout,
    InvalidAgentResponse,
)


class A2AClient:
    """Client for communicating with specialist agents over A2A protocol."""

    def __init__(self, timeout: float = 20.0, transport: Optional[httpx.BaseTransport] = None):
        self.timeout = timeout
        self.transport = transport

    def _get_http_client(self) -> httpx.Client:
        return httpx.Client(timeout=self.timeout, transport=self.transport)

    def fetch_agent_card(self, base_url: str) -> AgentDescriptor:
        """Fetch and parse Agent Card from the well-known discovery endpoint."""
        url = f"{base_url.rstrip('/')}/.well-known/agent-card.json"
        try:
            with self._get_http_client() as client:
                res = client.get(url)
                if res.status_code != 200:
                    raise AgentUnavailable(
                        f"Agent card fetch failed with status {res.status_code} at {url}"
                    )
                data = res.json()
                skills = [s.get("id") or s.get("name") for s in data.get("skills", [])]
                return AgentDescriptor(
                    name=data.get("name", "Unknown Agent"),
                    url=base_url,
                    skills=skills,
                    description=data.get("description", ""),
                )
        except httpx.TimeoutException as e:
            raise AgentTimeout(f"Timeout fetching agent card from {url}") from e
        except (httpx.ConnectError, httpx.NetworkError) as e:
            raise AgentUnavailable(f"Agent endpoint unavailable at {url}: {e}") from e
        except Exception as e:
            raise InvalidAgentResponse(f"Failed to parse agent card from {url}: {e}") from e

    def send_message(self, base_url: str, text: str) -> dict[str, Any]:
        """Send message to specialist agent via A2A JSON-RPC or message endpoint.

        Returns:
            Parsed structured response dictionary.
        """
        import uuid
        rpc_url = f"{base_url.rstrip('/')}/"
        payload = {
            "jsonrpc": "2.0",
            "method": "SendMessage",
            "params": {
                "message": {
                    "message_id": f"msg-{uuid.uuid4().hex[:8]}",
                    "role": "ROLE_USER",
                    "parts": [{"text": text}],
                }
            },
            "id": "1",
        }
        headers = {"A2A-Version": "1.0"}

        try:
            with self._get_http_client() as client:
                res = client.post(rpc_url, json=payload, headers=headers)
                if res.status_code != 200:
                    raise AgentUnavailable(
                        f"A2A request to {rpc_url} failed with HTTP {res.status_code}"
                    )

                body = res.json()
                if "error" in body:
                    raise InvalidAgentResponse(
                        f"Agent returned JSON-RPC error: {body['error']}"
                    )

                result_part = body.get("result", {})
                # Extract text from result message or task
                msg = result_part.get("message") or result_part
                parts = msg.get("parts", [])
                if not parts:
                    return result_part

                raw_text = parts[0].get("text", "")
                try:
                    return json.loads(raw_text)
                except Exception:
                    return {"text": raw_text}

        except httpx.TimeoutException as e:
            raise AgentTimeout(f"A2A request to {rpc_url} timed out after {self.timeout}s") from e
        except (httpx.ConnectError, httpx.NetworkError) as e:
            raise AgentUnavailable(f"A2A agent service at {rpc_url} is unreachable: {e}") from e
        except (AgentUnavailable, AgentTimeout, InvalidAgentResponse):
            raise
        except Exception as e:
            raise InvalidAgentResponse(f"Unexpected error communicating with agent at {rpc_url}: {e}") from e
