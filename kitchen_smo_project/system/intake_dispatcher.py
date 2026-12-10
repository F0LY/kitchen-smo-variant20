from model.order import Order

class OrderIntakeDispatcher:
    """Accept orders; route directly to a free cook or place them on the dense belt."""
    def __init__(self, buffer, stats):
        self.buffer, self.stats = buffer, stats


    def accept(self, order, expeditor, now, calendar):
        self.stats.on_arrival(order)
        cook = expeditor.find_free_cook() if self.buffer.is_empty() else None
        if cook is not None:
            end_time = cook.start(order, now)
            self.stats.on_service_start(order, cook)
            calendar.schedule(end_time, "COOK_FINISH", cook)
            return {"direct": True, "rejected": None, "cook": cook, "end_time": end_time}
        rejected = None
        if self.buffer.is_full():
            rejected = self.buffer.remove_last()
            self.stats.on_reject(rejected)
        self.buffer.put(order)
        expeditor.dispatch(now, calendar)
        return {"direct": False, "rejected": rejected, "cook": None, "end_time": None}
