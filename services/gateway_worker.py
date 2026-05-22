"""Background worker for processing queued gateway transactions.

This module polls the local SQLite state store for queued transactions,
executes outbound POST calls, and applies per-target circuit breakers
and retry backoff.
"""

from __future__ import annotations

import asyncio
import json
import sqlite3
import time
from typing import Any, TypedDict, cast

import httpx

from services.circuit_breaker import CircuitBreaker
from services.retry_handler import calculate_backoff


DB_PATH: str = "gateway_state.db"


class QueuedTransaction(TypedDict):
	"""Normalized representation of a queued transaction row."""

	id: str
	target_url: str
	payload: str
	status: str
	retry_count: int
	updated_at: float


# Maps target URLs to their own CircuitBreaker instance.
CIRCUIT_MAP: dict[str, CircuitBreaker] = {}


def _fetch_queued_transactions() -> list[QueuedTransaction]:
	with sqlite3.connect(DB_PATH) as conn:
		conn.row_factory = sqlite3.Row
		rows = conn.execute(
			"""
			SELECT id, target_url, payload, status, retry_count, updated_at
			FROM transactions
			WHERE status = ?
			""",
			("QUEUED",),
		).fetchall()

	return [cast(QueuedTransaction, dict(row)) for row in rows]


def _mark_success(tx_id: str) -> None:
	with sqlite3.connect(DB_PATH) as conn:
		conn.execute(
			"""
			UPDATE transactions
			SET status = ?, updated_at = ?
			WHERE id = ?
			""",
			("SUCCESS", time.time(), tx_id),
		)


def _mark_failed_with_backoff(tx_id: str, retry_count: int, next_attempt_at: float) -> None:
	with sqlite3.connect(DB_PATH) as conn:
		conn.execute(
			"""
			UPDATE transactions
			SET retry_count = ?, updated_at = ?
			WHERE id = ?
			""",
			(retry_count, next_attempt_at, tx_id),
		)


async def process_queued_transactions() -> None:
	"""Continuously poll the database and process queued transactions."""
	while True:
		await asyncio.sleep(5)

		try:
			queued = await asyncio.to_thread(_fetch_queued_transactions)
		except sqlite3.Error:
			# Database may be temporarily locked/busy; retry next cycle.
			continue

		now = time.time()
		for tx in queued:
			# Respect retry backoff. We reuse updated_at as 'next attempt at'.
			if tx["updated_at"] > now:
				continue

			target_url = tx["target_url"]
			breaker = CIRCUIT_MAP.setdefault(target_url, CircuitBreaker())
			if not breaker.can_execute():
				continue

			try:
				payload_obj: Any = json.loads(tx["payload"]) if tx["payload"] else {}
			except json.JSONDecodeError:
				payload_obj = {}

			try:
				async with httpx.AsyncClient() as client:
					response = await client.post(target_url, json=payload_obj)

				if 200 <= response.status_code < 300:
					breaker.record_success()
					await asyncio.to_thread(_mark_success, tx["id"])
				else:
					breaker.record_failure()
					delay = calculate_backoff(tx["retry_count"])
					next_attempt_at = time.time() + delay
					await asyncio.to_thread(
						_mark_failed_with_backoff,
						tx["id"],
						tx["retry_count"] + 1,
						next_attempt_at,
					)
			except Exception:
				breaker.record_failure()
				delay = calculate_backoff(tx["retry_count"])
				next_attempt_at = time.time() + delay
				await asyncio.to_thread(
					_mark_failed_with_backoff,
					tx["id"],
					tx["retry_count"] + 1,
					next_attempt_at,
				)
