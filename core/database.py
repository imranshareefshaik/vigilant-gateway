import json
import sqlite3
import time


def init_db() -> None:
	"""Create the transactions table if it does not already exist."""
	with sqlite3.connect("gateway_state.db") as conn:
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS transactions (
				id TEXT PRIMARY KEY,
				target_url TEXT,
				payload TEXT,
				status TEXT NOT NULL DEFAULT 'QUEUED',
				retry_count INTEGER NOT NULL DEFAULT 0,
				updated_at REAL NOT NULL
			)
			"""
		)


def save_transaction(tx_id: str, url: str, payload_dict: dict) -> None:
	"""Insert a new transaction row with the current timestamp."""
	payload_json = json.dumps(payload_dict)
	updated_at = time.time()

	with sqlite3.connect("gateway_state.db") as conn:
		conn.execute(
			"""
			INSERT INTO transactions (id, target_url, payload, updated_at)
			VALUES (?, ?, ?, ?)
			""",
			(tx_id, url, payload_json, updated_at),
		)


def update_transaction_status(tx_id: str, status: str) -> None:
	"""Safely update the status of a transaction row."""
	with sqlite3.connect("gateway_state.db") as conn:
		conn.execute(
			"""
			UPDATE transactions
			SET status = ?, updated_at = ?
			WHERE id = ?
			""",
			(status, time.time(), tx_id),
		)
