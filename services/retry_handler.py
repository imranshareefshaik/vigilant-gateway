"""Retry backoff helpers for the API gateway service."""

from __future__ import annotations

import random


MAX_BACKOFF_DELAY: float = 30.0


def calculate_backoff(retry_count: int, base_delay: float = 2.0) -> float:
	"""Calculate an exponential backoff delay with jitter.

	Args:
		retry_count: Zero-based retry attempt number.
		base_delay: Starting delay in seconds.

	Returns:
		The calculated delay as a float, capped at 30.0 seconds.
	"""
	# Exponential backoff grows quickly with each retry attempt.
	delay = base_delay * (2 ** retry_count)

	# Add jitter to reduce synchronized retries across clients.
	delay += random.uniform(0, 1)

	# Enforce the absolute maximum delay.
	return float(min(delay, MAX_BACKOFF_DELAY))
