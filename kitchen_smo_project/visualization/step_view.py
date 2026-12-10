class StepView:
    """Terminal view: formalized scheme and compact current state."""
    @staticmethod
    def render(engine):
        sources = "И1 КАССА | И2 ПРИЛОЖЕНИЕ | И3 АГРЕГАТОРЫ"
        buffer_orders = engine.buffer.snapshot()
        belt = "  ".join(f"[{i+1}:#{o.order_id}/И{o.source_id}]" for i, o in enumerate(buffer_orders)) or "[пусто]"
        cooks = [f"П{c.cook_id}: свободен" if c.is_free() else f"П{c.cook_id}: #{c.current.order_id}/И{c.current.source_id}" for c in engine.cooks]
        total = sum(engine.stats.generated)
        rejected_pct = 100 * engine.stats.rejected / total if total else 0.0
        print("\n" + "=" * 88)
        print(f"ОД2 · шаг {engine.step_number} · t={engine.now:.3f} · {engine.last_action}")
        print("=" * 88)
        print(f"Источники: {sources} | поступило: И1={engine.stats.generated[0]} И2={engine.stats.generated[1]} И3={engine.stats.generated[2]}")
        print("Схема: И1/И2/И3 -> ДП -> БП -> ДВ -> повара; свободный повар получает заказ напрямую")
        print(f"Тикет-лента ({engine.buffer.size()}/{engine.buffer.capacity}): {belt}")
        print("ПОВАРА: " + " | ".join(cooks))
        print(f"Кольцевой указатель: П{engine.expeditor.ring_pointer + 1}")
        print(f"Поступило: {total} | готово: {engine.stats.served} | вытеснено: {engine.stats.rejected} ({rejected_pct:.1f}%) | в системе: {engine.buffer.size()+sum(not c.is_free() for c in engine.cooks)}")
        print("=" * 88)
