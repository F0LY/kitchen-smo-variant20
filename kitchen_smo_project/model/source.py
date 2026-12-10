import random
from .order import Order


class Source:
    MENUS = ["бургер и картофель", "комбо", "сэндвич", "наггетсы", "напиток и закуска"]
    NAMES = {1: "касса", 2: "мобильное приложение", 3: "агрегаторы доставки"}

    def __init__(self, source_id: int, a: float, b: float, rng: random.Random):
        self.source_id, self.a, self.b, self.rng = source_id, a, b, rng
        self.generated = 0


    def next_interval(self) -> float:
        return self.rng.uniform(self.a, self.b)


    def generate(self, now: float, order_id: int) -> Order:
        self.generated += 1
        return Order(order_id, self.source_id, self.rng.choice(self.MENUS), now)
