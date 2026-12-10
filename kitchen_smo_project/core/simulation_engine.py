import random
from core.event_calendar import EventCalendar
from model.source import Source
from system.ticket_buffer import TicketBuffer
from system.cook import Cook
from stats.stats_collector import StatsCollector
from system.intake_dispatcher import OrderIntakeDispatcher
from system.expeditor_dispatcher import ExpeditorDispatcher


class SimulationEngine:
    def __init__(self, cook_count=4, buffer_capacity=5, mean_service=5.0,
                 arrival_min=1.0, arrival_max=3.0, duration=1000.0, seed=None):
        self.rng = random.Random(seed)
        self.now, self.duration, self.step_number = 0.0, float(duration), 0
        self.finished = False
        self.calendar = EventCalendar()
        self.sources = [Source(i, arrival_min, arrival_max, random.Random(self.rng.randrange(1 << 30))) for i in range(1, 4)]
        self.source_next = {}
        self.buffer = TicketBuffer(buffer_capacity)
        self.cooks = [Cook(i, mean_service, random.Random(self.rng.randrange(1 << 30))) for i in range(1, cook_count + 1)]
        self.stats = StatsCollector(cook_count)
        self.intake = OrderIntakeDispatcher(self.buffer, self.stats)
        self.expeditor = ExpeditorDispatcher(self.buffer, self.cooks, self.stats)
        self.next_order_id = 1
        self.last_action = "Модель создана. Нажмите «Шаг», чтобы начать."
        self.history = []
        self._initialize()

    def _initialize(self):
        for source in self.sources:
            t = source.next_interval()
            self.source_next[source.source_id] = t
            self.calendar.schedule(t, "ARRIVAL", source)



    def _arrival(self, source):
        order = source.generate(self.now, self.next_order_id)
        self.next_order_id += 1
        result = self.intake.accept(order, self.expeditor, self.now, self.calendar)
        if result["direct"]:
            self.last_action = f"Заказ #{order.order_id} от И{source.source_id}: сразу передан повару П{result['cook'].cook_id}; готовность t={result['end_time']:.3f}."
        else:
            if result["rejected"]:
                self.last_action = f"Заказ #{order.order_id} от И{source.source_id} поставлен на ленту; вытеснен самый свежий заказ #{result['rejected'].order_id}."
            else:
                self.last_action = f"Заказ #{order.order_id} от И{source.source_id} поставлен на тикет-ленту."
        next_time = self.now + source.next_interval()
        self.source_next[source.source_id] = next_time
        if next_time <= self.duration:
            self.calendar.schedule(next_time, "ARRIVAL", source)

    def _finish(self, cook):
        order = cook.finish(self.now)
        self.stats.on_service_end(order, cook)
        self.last_action = f"Повар П{cook.cook_id} завершил заказ #{order.order_id}."
        started = self.expeditor.dispatch(self.now, self.calendar)
        if started:
            cook2, order2, end_time = started[0]
            self.last_action += f" С ленты взят заказ #{order2.order_id} (FIFO), назначен П{cook2.cook_id}; готовность t={end_time:.3f}."

    def step(self):
        event = self.calendar.poll_next()
        if event is None or event.time > self.duration:
            self.finished = True
            return False
        self.now, self.step_number = event.time, self.step_number + 1
        if event.kind == "ARRIVAL":
            self._arrival(event.payload)
        elif event.kind == "COOK_FINISH":
            self._finish(event.payload)
        self.history.append(self.last_action)
        return True

    def run_auto(self):
        while self.step():
            pass
        return self.snapshot()


    def snapshot(self):
        total = sum(self.stats.generated)
        busy = sum(not c.is_free() for c in self.cooks)
        return {"time": self.now, "step": self.step_number, "sources": list(self.stats.generated),
                "buffer": self.buffer.snapshot(), "buffer_capacity": self.buffer.capacity,
                "cooks": self.cooks, "ring_pointer": self.expeditor.ring_pointer,
                "generated": total, "served": self.stats.served, "rejected": self.stats.rejected,
                "in_system": self.buffer.size() + busy, "last_action": self.last_action,
                "next_arrivals": dict(self.source_next), "finished": (self.calendar.peek_time() is None or self.calendar.peek_time() > self.duration)}

    def results(self):
        s = self.stats
        averages = lambda values: sum(values) / len(values) if values else 0.0
        total = sum(s.generated)
        rows = [
            ("Модельное время", f"{self.duration:.3f}"),
            ("Поступило заказов", str(total)),
            ("Приготовлено", str(s.served)),
            ("Отказов (вытеснено с ленты)", str(s.rejected)),
            ("Доля отказов", f"{100*s.rejected/total if total else 0:.2f}%"),
            ("Осталось в системе", str(self.buffer.size()+sum(not c.is_free() for c in self.cooks))),
            ("Среднее ожидание повара", f"{averages(s.wait_samples):.4f}"),
            ("Среднее приготовление", f"{averages(s.service_samples):.4f}"),
            ("Среднее пребывание (завершённые)", f"{averages(s.system_samples):.4f}"),
            ("", ""),
            ("ПОДРОБНАЯ СТАТИСТИКА ПО ИСТОЧНИКАМ", ""),
        ]
        source_names = {1: "И1 — касса", 2: "И2 — мобильное приложение", 3: "И3 — агрегаторы"}
        buffered_by_source = [0, 0, 0]
        for order in self.buffer.snapshot():
            buffered_by_source[order.source_id - 1] += 1
        cooking_by_source = [0, 0, 0]
        for cook in self.cooks:
            if not cook.is_free() and cook.current is not None:
                cooking_by_source[cook.current.source_id - 1] += 1
        for source_id in range(1, 4):
            idx = source_id - 1
            generated = s.generated[idx]
            share = 100 * generated / total if total else 0.0
            active = buffered_by_source[idx] + cooking_by_source[idx]
            rows.extend([
                (source_names[source_id], f"{generated} заказов ({share:.2f}% потока)"),
                (f"  Приготовлено от И{source_id}", str(s.served_by_source[idx])),
                (f"  Отказано от И{source_id}", str(s.rejected_by_source[idx])),
                (f"  Ожидает на ленте от И{source_id}", str(buffered_by_source[idx])),
                (f"  Готовится у поваров от И{source_id}", str(cooking_by_source[idx])),
                (f"  Всего ещё в системе от И{source_id}", str(active)),
            ])
        for c in self.cooks:
            busy_end = self.duration if self.finished else self.now
            busy = c.busy_time + max(0.0, busy_end-c.busy_since) if c.busy_since is not None else c.busy_time
            util = busy / self.duration if self.duration > 0 else 0.0
            rows.append((f"Повар П{c.cook_id}: загрузка / заказов", f"{util*100:.2f}% / {c.completed}"))
        return rows
