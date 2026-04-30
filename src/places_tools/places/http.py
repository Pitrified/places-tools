"""Shared HTTP layer for Places API clients.

Centralises timeout, retry, and transport configuration so the sync and
async clients behave identically.

Default timeout is 10 seconds. Network and 5xx errors are retried up to
3 times with httpx's built-in connection-level retry transport.
"""

from __future__ import annotations

import httpx

DEFAULT_TIMEOUT_SECONDS = 10.0
DEFAULT_RETRIES = 3


def build_sync_client(
    *,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    retries: int = DEFAULT_RETRIES,
) -> httpx.Client:
    """Build a configured ``httpx.Client`` for Places API calls.

    Args:
        timeout: Per-request timeout in seconds.
        retries: Connection-level retries for transient network errors.

    Returns:
        A configured synchronous httpx client.
    """
    transport = httpx.HTTPTransport(retries=retries)
    return httpx.Client(timeout=timeout, transport=transport)


def build_async_client(
    *,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    retries: int = DEFAULT_RETRIES,
) -> httpx.AsyncClient:
    """Build a configured ``httpx.AsyncClient`` for Places API calls.

    Args:
        timeout: Per-request timeout in seconds.
        retries: Connection-level retries for transient network errors.

    Returns:
        A configured asynchronous httpx client.
    """
    transport = httpx.AsyncHTTPTransport(retries=retries)
    return httpx.AsyncClient(timeout=timeout, transport=transport)
