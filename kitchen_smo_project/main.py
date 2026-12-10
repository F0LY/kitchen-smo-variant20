import argparse
from core.simulation_engine import SimulationEngine
from visualization.step_view import StepView


def main():
    parser = argparse.ArgumentParser(description="СМО кухня фастфуд-ресторана, вариант 20")
    parser.add_argument("--mode", choices=["gui", "auto", "step"], default="gui", help="gui — графический интерфейс, auto/step — терминальная схема")
    parser.add_argument("--duration", type=float, default=1000.0)
    parser.add_argument("--cooks", type=int, default=4)
    parser.add_argument("--buffer", type=int, default=5)
    parser.add_argument("--mean-service", type=float, default=5.0)
    parser.add_argument("--arrival-min", type=float, default=1.0)
    parser.add_argument("--arrival-max", type=float, default=3.0)
    args = parser.parse_args()
    if args.mode == "gui":
        from gui import main as gui_main
        gui_main()
        return
    if args.cooks < 1 or args.buffer < 1 or args.duration <= 0 or args.mean_service <= 0 or args.arrival_min < 0 or args.arrival_max <= args.arrival_min:
        parser.error("Параметры некорректны: повара/буфер >= 1; длительность/среднее обслуживание > 0; arrival-max > arrival-min >= 0")
    engine = SimulationEngine(args.cooks, args.buffer, args.mean_service, args.arrival_min, args.arrival_max, args.duration)
    if args.mode == "step":
        print("Пошаговый ОД2. Enter — следующее событие; q — выход.")
        while engine.calendar.peek_time() is not None and engine.calendar.peek_time() <= engine.duration:
            cmd = input("Enter/q: ").strip().lower()
            if cmd == "q":
                break
            if not engine.step():
                break
            StepView.render(engine)
    else:
        print("ОР1 — автоматическое моделирование. Схема выводится после каждого события.\n")
        while engine.step():
            StepView.render(engine)
    print("\nОР1 — РЕЗУЛЬТАТЫ")
    for name, value in engine.results():
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
