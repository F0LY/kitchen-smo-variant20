from model.order import Order


class TicketBuffer:
    """Dense ticket belt: FIFO insertion, newest-ticket removal on overflow, FIFO dispatch."""
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.slots: list[Order] = []

    def is_full(self) -> bool: return len(self.slots) >= self.capacity
    def is_empty(self) -> bool: return not self.slots
    def size(self) -> int: return len(self.slots)
    def put(self, order: Order):
        if self.is_full(): raise RuntimeError("Ticket buffer is full")
        self.slots.append(order)
        return len(self.slots)
    def remove_last(self) -> Order: return self.slots.pop()
    def poll_first(self) -> Order: return self.slots.pop(0)
    def snapshot(self): return list(self.slots)
