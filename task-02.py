import random
from typing import Dict
import time
from collections import deque

class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        # Store rate limit configuration
        self.window_size = window_size
        self.max_requests = max_requests

        # Store message timestamps for each user
        self.users_history: Dict[str, deque] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        # Skip if user does not exist
        if user_id not in self.users_history:
            return

        user_window = self.users_history[user_id]

        # Remove all timestamps outside the sliding window
        while (
            user_window
            and current_time - user_window[0] >= self.window_size
        ):
            user_window.popleft()

        # Remove user record if no messages remain
        if not user_window:
            del self.users_history[user_id]

    def can_send_message(self, user_id: str) -> bool:
        current_time = time.time()

        # Clean outdated timestamps before checking
        self._cleanup_window(user_id, current_time)

        # New user can always send a message
        if user_id not in self.users_history:
            return True

        # Check if user exceeded the limit
        return len(self.users_history[user_id]) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        current_time = time.time()

        # Check whether the message is allowed
        if not self.can_send_message(user_id):
            return False

        # Create a queue for a new user
        if user_id not in self.users_history:
            self.users_history[user_id] = deque()

        # Save message timestamp
        self.users_history[user_id].append(current_time)

        return True

    def time_until_next_allowed(self, user_id: str) -> float:
        current_time = time.time()

        # Remove outdated timestamps first
        self._cleanup_window(user_id, current_time)

        # User can send immediately
        if (
            user_id not in self.users_history
            or len(self.users_history[user_id]) < self.max_requests
        ):
            return 0.0

        oldest_message = self.users_history[user_id][0]

        return max(
            0.0,
            self.window_size - (current_time - oldest_message)
        )


# Demonstration
def test_rate_limiter():
    # Create rate limiter: 10-second window, 1 message allowed
    limiter = SlidingWindowRateLimiter(
        window_size=10,
        max_requests=1
    )

    print("\n=== Message stream simulation ===")

    for message_id in range(1, 11):
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(
            f"Message {message_id:2d} | User {user_id} | "
            f"{'✓' if result else f'× (wait {wait_time:.1f}s)'}"
        )

        # Random delay between messages
        time.sleep(random.uniform(0.1, 1.0))

    print("\nWaiting 4 seconds...")
    time.sleep(4)

    print("\n=== New message series after waiting ===")

    for message_id in range(11, 21):
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(
            f"Message {message_id:2d} | User {user_id} | "
            f"{'✓' if result else f'× (wait {wait_time:.1f}s)'}"
        )

        # Random delay between messages
        time.sleep(random.uniform(0.1, 1.0))

if __name__ == "__main__":
    test_rate_limiter()