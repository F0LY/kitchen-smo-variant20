import random
from typing import Optional
from model.order import Order


class Cook:
    def __init__(self, cook_id: int, mean_service: float, rng: random.Random):
        self.cook_id, self.mean_service, self.rng = cook_id, mean_service, rng
        self.current: Optional[Order] = None
        self.busy_since: Optional[float] = None
        self.busy_time = 0.0
        self.completed = 0

    def is_free(self) -> bool: return self.current is None
    def next_service_time(self) -> float: return self.rng.expovariate(1.0 / self.mean_service)

    def start(self, order: Order, now: float) -> float:
        self.current, self.busy_since = order, now
        order.service_start = now
        return now + self.next_service_time()

    def finish(self, now: float) -> Order:
        if self.current is None: raise RuntimeError("Cook has no active order")
        order = self.current
        order.service_end = now
        self.busy_time += now - (self.busy_since if self.busy_since is not None else now)
        self.current, self.busy_since = None, None
        self.completed += 1
        return order
