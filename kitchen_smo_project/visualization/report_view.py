class ReportView:
    """Печать итогового отчёта ОР1 в терминал."""

    @staticmethod
    def render(engine):
        print("\n" + "=" * 72 + "\nИТОГИ МОДЕЛИРОВАНИЯ (ОР1)\n" + "=" * 72)
        for name, value in engine.results():
            if name:
                print(f"{name}: {value}")
            else:
                print()
        print("=" * 72)
