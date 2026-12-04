from .term_handler import (
    RETURN_RESET,
    open_raw_mode,
    read_key,
    write_flush,
)


POSIX_MAP = {
    "\x1b[A": "UP",
    "\x1b[B": "DOWN",
    "\x1b[C": "RIGHT",
    "\x1b[D": "LEFT",
    "\t": "TAB",
    "\r": "ENTER",
    "\x1b": "ESCAPE, Goodbye",
    "\x7f": "BACKSPACE",
}


def main():
    raw = ""
    with open_raw_mode():
        while raw != "\x1b":  # ESCAPE
            raw = read_key()
            if raw in POSIX_MAP.keys():
                write_flush(f"{RETURN_RESET}{POSIX_MAP[raw]}")
            else:
                write_flush(f"{RETURN_RESET}{repr(raw)}")


if __name__ == "__main__":
    main()
