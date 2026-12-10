class StatsCollector:
    def __init__(self, cook_count: int):
        # Индексы 0, 1, 2 соответствуют источникам И1, И2 и И3.
        self.generated = [0, 0, 0]
        self.served_by_source = [0, 0, 0]
        self.rejected_by_source = [0, 0, 0]
        self.rejected = 0
        self.served = 0
        self.wait_samples, self.service_samples, self.system_samples = [], [], []
        self.cook_count = cook_count

    def on_arrival(self, order): self.generated[order.source_id - 1] += 1
    def on_reject(self, order):
        self.rejected += 1
        self.rejected_by_source[order.source_id - 1] += 1

    def on_service_start(self, order, cook):
        self.wait_samples.append(order.wait_time())

    def on_service_end(self, order, cook):
        self.served += 1
        self.served_by_source[order.source_id - 1] += 1
        self.service_samples.append(order.service_time())
        self.system_samples.append(order.system_time())

    @staticmethod
    def average(values): return sum(values) / len(values) if values else 0.0
