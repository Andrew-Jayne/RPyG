import os
import select
import sys
import termios
import tty
from collections.abc import Generator
from contextlib import contextmanager
from typing import Final, overload, Literal


STD_IN_FD = sys.stdin.fileno()
STD_OUT = sys.stdout

CARIDGE_RET = "\r"
ESCAPE = "\x1b"
TURN_OFF_CURSOR = "[?25l"
TURN_ON_CURSOR = "[?25h"
CLEAR_CURRENT_LINE = "[2K"
HIDE_CURSOR = f"{ESCAPE}{TURN_OFF_CURSOR}"
RETURN_RESET = f"{CARIDGE_RET}{ESCAPE}{CLEAR_CURRENT_LINE}"
SHOW_CURSOR = f"{ESCAPE}{TURN_ON_CURSOR}{CARIDGE_RET}"

# terminal control set attributes
RIGHT_NOW = termios.TCSANOW
AFTER_DRAIN = termios.TCSADRAIN
AFTER_FLUSH = termios.TCSAFLUSH


@contextmanager
def open_raw_mode() -> Generator[None]:
    initial_terminal_attrs = tty.setraw(STD_IN_FD)
    if STD_OUT.write(HIDE_CURSOR) != len(HIDE_CURSOR):
        raise RuntimeError()

    try:
        yield

    finally:
        termios.tcsetattr(STD_IN_FD, AFTER_DRAIN, initial_terminal_attrs)
        if STD_OUT.write(f"{SHOW_CURSOR}\n") != len(SHOW_CURSOR) + 1:
            raise RuntimeError()
        if STD_OUT.flush() is not None:
            raise RuntimeError()


@overload
def read_key(wait: Literal[True] = True) -> str: ...


@overload
def read_key(wait: Literal[False] = False) -> str | None: ...


def read_key(wait: bool = True) -> str | None:
    if select.select([STD_IN_FD], [], [], 0)[0] == [] and wait is False:
        return None
    ANSI_MAX_LEN: Final[int] = 12
    ONE: Final[int] = 1

    char = os.read(STD_IN_FD, ONE).decode("latin-1")  # fd, len
    if char == "\x1b":
        buffer = char
        for _ in range(ANSI_MAX_LEN):
            # check if stdio is empty
            if select.select([STD_IN_FD], [], [], 0)[0] == []:
                break

            buffer += os.read(STD_IN_FD, ONE).decode("latin-1")
        return buffer
    return char


def write_flush(payload: str) -> None:
    if STD_OUT.write(payload) != len(payload):
        raise RuntimeError()
    if STD_OUT.flush() is not None:
        raise RuntimeError()
