from dataclasses import dataclass


@dataclass
class Event:
    time: float
    serial: int
    kind: str
    payload: object = None
