from system.ticket_buffer import TicketBuffer
from system.cook import Cook
from stats.stats_collector import StatsCollector
from core.event_calendar import EventCalendar


class ExpeditorDispatcher:
    def __init__(self, buffer: TicketBuffer, cooks: list[Cook], stats: StatsCollector):
        self.buffer, self.cooks, self.stats = buffer, cooks, stats
        self.ring_pointer = 0


    def find_free_cook(self):
        n = len(self.cooks)
        for offset in range(n):
            idx = (self.ring_pointer + offset) % n
            if self.cooks[idx].is_free():
                self.ring_pointer = (idx + 1) % n  # D2P2 ring search
                return self.cooks[idx]
        return None


    def dispatch(self, now: float, calendar: EventCalendar):
        started = []
        while not self.buffer.is_empty():
            cook = self.find_free_cook()
            if cook is None: break
            order = self.buffer.poll_first()  # D2B1 FIFO
            end_time = cook.start(order, now)
            self.stats.on_service_start(order, cook)
            calendar.schedule(end_time, "COOK_FINISH", cook)
            started.append((cook, order, end_time))
        return started
