from dataclasses import dataclass
from typing import Literal

_Status = Literal["active", "warning", "idle"]

_IDLE_THRESHOLD = 180
_GRACE = 30

# Dłuższa przerwa między krokami pętli oznacza, że komputer spał
_MAX_GAP = 10


@dataclass
class Session:
    """Podział czasu na pracę i bezczynność.

    Przerwa bez interakcji zostaje w pracy, jeśli interakcja nastąpi przed
    upływem _IDLE_THRESHOLD + _GRACE. W przeciwnym razie cała przerwa, licząc
    od ostatniej interakcji, przechodzi do bezczynności.

    Uśpienie komputera liczy się jako bezczynność, razem z przerwą przed nim.
    """

    active: float = 0.0
    idle: float = 0.0
    # Część active od ostatniej interakcji, cofana do idle, jeśli interakcja nie nastąpi
    pending: float = 0.0

    @property
    def total(self) -> float:
        return self.active + self.idle

    def assign_elapsed(self, elapsed: float, last_input: float) -> None:
        slept = elapsed > _MAX_GAP
        if status(last_input) == "idle" or slept:
            self.active -= self.pending
            self.idle += self.pending + elapsed
            self.pending = 0.0
            return

        self.active += elapsed
        # Interakcja praktycznie zeruje pending, w innym przypadku rośnie wraz z active
        self.pending = min(self.pending + elapsed, last_input)


def status(last_input: float) -> _Status:
    if last_input < _IDLE_THRESHOLD:
        return "active"

    if last_input < _IDLE_THRESHOLD + _GRACE:
        return "warning"

    return "idle"
