from dataclasses import dataclass
from typing import Optional

@dataclass
class Order:
    order_id: int
    source_id: int
    items: str
    created_at: float
    service_start: Optional[float] = None
    service_end: Optional[float] = None

    def wait_time(self) -> float:
        return self.service_start - self.created_at if self.service_start is not None else 0.0


    def service_time(self) -> float:
        return self.service_end - self.service_start if self.service_start is not None and self.service_end is not None else 0.0


    def system_time(self) -> float:
        return self.service_end - self.created_at if self.service_end is not None else 0.0
