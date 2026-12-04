from collections.abc import Generator
from dataclasses import dataclass

from ansi_tools.term_handler import ESCAPE


@dataclass(kw_only=True, frozen=True, slots=True)
class AnsiCoordinate:
    x_pos: int
    y_pos: int

    ## need validator that x and y can't 0, because they can't be


class AnsiFrameBuffer:
    frame_dict: dict[AnsiCoordinate, str]
    _x_resolution: int
    _y_resolution: int

    def __init__(self, x_resolution: int, y_resolution: int) -> None:
        frame_dict: dict[AnsiCoordinate, str] = {}
        for y_coordinate in range(y_resolution):
            for x_coordinate in range(x_resolution):
                ## sneaky trick here to shift all cords into ANSI base 1 instead of base 0
                frame_dict[
                    AnsiCoordinate(x_pos=x_coordinate + 1, y_pos=y_coordinate + 1)
                ] = ""

        self.frame_dict = frame_dict
        self._x_resolution = x_resolution
        self._y_resolution = y_resolution

    def dump_ansi(self) -> str:
        cell_list: list[str] = []
        for cell, char in self.frame_dict.items():
            cell_list.append(f"{ESCAPE}[{cell.y_pos};{cell.x_pos}H{char}")
        return "".join(cell_list)

    def update_cell(self, location: AnsiCoordinate, value: str) -> None:
        self.frame_dict[location] = value

    def update_row(self, y_pos: int, value: str) -> None:
        for x_postion, char in enumerate(value):
            self.frame_dict[AnsiCoordinate(x_pos=x_postion, y_pos=y_pos)] = char

    @property
    def x_range(self) -> tuple[int, int]:
        """Unpack with `*frame.x_range` into range() to base 1 array math"""
        return (1, self._x_resolution + 1)

    @property
    def y_range(self) -> tuple[int, int]:
        """Unpack with `*frame.y_range` into range() to base 1 array math"""
        return (1, self._y_resolution + 1)

    @property
    def size(self) -> int:
        return self._x_resolution * self._y_resolution

    def iterate(self) -> Generator[tuple[AnsiCoordinate, int]]:
        for index, cell_coordinate in enumerate(self.frame_dict.keys()):
            yield (cell_coordinate, index)

    def load_str(
        self,
        input: str,
    ) -> None:
        """
        Pass a str of the frame you want, will be loaded
        """
        stripped = input.replace("\n", "")
        if len(stripped) != self.size:
            raise ValueError(
                f"input str is too short. Expected {self.size}, got {len(input)}",
            )

        for cell, index in self.iterate():
            self.frame_dict[cell] = str(stripped[index])  # is a str, but just incase
