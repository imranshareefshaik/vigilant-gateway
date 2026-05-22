"""Thread-safe circuit breaker implementation."""

from __future__ import annotations

import threading
import time


class CircuitBreaker:
	"""Thread-safe circuit breaker for a single destination service."""

	CLOSED: str = "CLOSED"
	OPEN: str = "OPEN"
	HALF_OPEN: str = "HALF-OPEN"

	def __init__(self, failure_threshold: int = 3, recovery_time: int = 20) -> None:
		self.failure_threshold: int = failure_threshold
		self.recovery_time: int = recovery_time
		self.failure_count: int = 0
		self.state: str = self.CLOSED
		self.last_state_change: float = time.time()
		self._lock = threading.Lock()

	def can_execute(self) -> bool:
		with self._lock:
			if self.state == self.CLOSED:
				return True

			if self.state == self.OPEN:
				now = time.time()
				if now - self.last_state_change >= self.recovery_time:
					self.state = self.HALF_OPEN
					self.last_state_change = now
					return True
				return False

			return True

	def record_success(self) -> None:
		with self._lock:
			self.failure_count = 0
			self.state = self.CLOSED
			self.last_state_change = time.time()

	def record_failure(self) -> None:
		with self._lock:
			self.failure_count += 1
			if self.failure_count >= self.failure_threshold and self.state != self.OPEN:
				self.state = self.OPEN
				self.last_state_change = time.time()
