from enum import StrEnum
from typing import Literal, overload

from .term_handler import read_key


class Controls(StrEnum):
    UP = "UP"
    DOWN = "DOWN"
    LEFT = "LEFT"
    RIGHT = "RIGHT"
    CONFIRM = "CONFIRM"
    REJECT = "REJECT"


class Keys(StrEnum):
    UP = "\x1b[A"
    DOWN = "\x1b[B"
    RIGHT = "\x1b[C"
    LEFT = "\x1b[D"
    ENTER = "\r"
    ESCAPE = "\x1b"


@overload
def tui_controller(wait: Literal[True] = True) -> Controls: ...


@overload
def tui_controller(wait: Literal[False] = False) -> Controls | None: ...


def tui_controller(wait: bool = True) -> Controls | None:
    while True:
        key = read_key(wait)
        match key:
            case Keys.UP:
                return Controls.UP
            case Keys.DOWN:
                return Controls.DOWN
            case Keys.RIGHT:
                return Controls.RIGHT
            case Keys.LEFT:
                return Controls.LEFT
            case Keys.ENTER:
                return Controls.CONFIRM
            case Keys.ESCAPE:
                return Controls.REJECT
            case _:
                if wait is False:
                    return None
                continue
