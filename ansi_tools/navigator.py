import time
from dataclasses import dataclass, field
from enum import StrEnum

from ansi_tools import controller, frame, term_handler


class Menu(StrEnum):
    HOME = "HOME"  # 0
    SETTINGS = "SETTINGS"  # 1
    CHAOS = "CHAOS"  # 2
    QUIT = "QUIT"  # 255


class MenuElement(StrEnum):
    CURSOR = "->"

    @staticmethod
    def set_selected(option: str) -> str:
        return f"[{option}]"

    @staticmethod
    def set_unselected(option: str) -> str:
        return option.replace("[", "").replace("]", "")

    @staticmethod
    def generate_menu_line(option: str, app_state: AppState) -> str:
        return f"={option.center(app_state.settings.window_size_xy[0] - 2)}="


@dataclass(slots=True)
class Settings:
    window_size_xy: tuple[int, int] = (80, 25)
    chaos_timer: float = 10
    chaos_fps: int = 20
    menu_fps: int = 60
    _menu_frame_rate_ns: int | None = None
    _chaos_frame_rate_ns: int | None = None

    @property
    def menu_frame_rate_ns(self) -> int:
        if self._menu_frame_rate_ns is None:
            self._menu_frame_rate_ns = 1_000_000_000 // self.menu_fps
        return self._menu_frame_rate_ns

    @property
    def chaos_frame_rate_ns(self) -> int:
        if self._chaos_frame_rate_ns is None:
            self._chaos_frame_rate_ns = 1_000_000_000 // self.chaos_fps
        return self._chaos_frame_rate_ns


@dataclass(slots=True)
class AppState:
    active_menu: Menu = Menu.HOME
    menu_options: list[str] = field(default_factory=list)
    quit_confirmed: bool = False
    quit_requsted: bool = False
    settings: Settings = field(default_factory=Settings)
    launch_time: int = field(default_factory=time.monotonic_ns)
    last_paint: int = field(default_factory=time.monotonic_ns)

    @property
    def frame_time_ns(self) -> int:
        return 1_000_000_000 // self.settings.menu_fps


MENU_START_X = 34
MENU_START_Y = 15
MENU_START_XY = (MENU_START_X, MENU_START_Y)

CENTER_X = 40
CENTER_Y = 13
CENTER_XY = (CENTER_X, CENTER_Y)

CURSOR_X = MENU_START_X - (len(MenuElement.CURSOR) + 1)


def get_empty_frame() -> str:
    with open("empty-frame.txt", "r") as frame_file:
        return frame_file.read()


def get_menu_frame() -> str:
    with open("menu-frame.txt", "r") as frame_file:
        return frame_file.read()


now = time.monotonic_ns()
app_state = AppState(launch_time=now, last_paint=now)
frame_buffer = frame.AnsiFrameBuffer(*app_state.settings.window_size_xy)
frame_buffer.load_str(get_empty_frame())

message = f"={'Press Escape to Quit'.center(app_state.settings.window_size_xy[0] - 1)}="


with term_handler.open_raw_mode():
    term_handler.write_flush(frame_buffer.dump_ansi())
    frame_buffer.load_str(get_menu_frame())
    frame_buffer.update_row(y_pos=CENTER_Y, value=message)
    term_handler.write_flush(frame_buffer.dump_ansi())
    action = None

    while app_state.quit_confirmed is False:
        if action == controller.Controls.REJECT:
            app_state.quit_confirmed = True

        if (
            time.monotonic_ns() - app_state.last_paint
        ) >= app_state.settings.menu_frame_rate_ns:
            if action is not None:
                frame_buffer.update_row(
                    y_pos=21,
                    value=f"={f'Last Action: {action}'.center(app_state.settings.window_size_xy[0] - 1)}=",
                )

            term_handler.write_flush(frame_buffer.dump_ansi())
        action = controller.tui_controller(wait=False)

    term_handler.write_flush(frame_buffer.dump_ansi())  # final frame buffer empty
