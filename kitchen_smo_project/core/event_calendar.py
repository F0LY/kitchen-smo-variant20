import heapq
from typing import Optional
from model.event import Event


class EventCalendar:
    def __init__(self):
        self._events = []
        self._serial = 0


    def schedule(self, time: float, kind: str, payload=None):
        self._serial += 1
        heapq.heappush(self._events, (time, self._serial, Event(time, self._serial, kind, payload)))


    def poll_next(self) -> Optional[Event]:
        return heapq.heappop(self._events)[2] if self._events else None


    def peek_time(self) -> Optional[float]:
        return self._events[0][0] if self._events else None


    def is_empty(self) -> bool:
        return not self._events
