from datetime import datetime, timezone, timedelta
from dataclasses import dataclass


@dataclass
class SRSResult:
    status:        str
    interval_days: float
    ease_factor:   float
    due_at:        datetime


def compute_next(
    grade: float,
    current_interval: float,
    current_ease:     float,
    review_count:     int,
) -> SRSResult:
    """
    Simplified SM-2 algorithm.

    grade: 0.0–1.0 from the LLM grader
    Returns the next status, interval, ease factor, and due date.
    """
    now = datetime.now(timezone.utc)

    if grade < 0.6:
        # Failed — reset to struggling, short interval
        return SRSResult(
            status        = "struggling",
            interval_days = 1.0,
            ease_factor   = max(1.3, current_ease - 0.2),
            due_at        = now + timedelta(days=1),
        )

    if grade < 0.8:
        # Passing but not solid
        status = "inprogress"
        new_ease = current_ease  # no change
    else:
        # Strong answer
        status   = "mastered"
        new_ease = min(current_ease + 0.1, 3.0)

    # SM-2 interval progression
    if review_count == 0:
        interval = 1.0
    elif review_count == 1:
        interval = 3.0
    else:
        interval = round(current_interval * new_ease, 1)

    return SRSResult(
        status        = status,
        interval_days = interval,
        ease_factor   = new_ease,
        due_at        = now + timedelta(days=interval),
    )