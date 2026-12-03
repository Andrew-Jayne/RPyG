from contextlib import AbstractContextManager
from typing import TYPE_CHECKING, Self, final

from RPyG.constructs import BorrowTrackedResource, EnemyParty, PlayerParty

## blegh, these things need to go elsewhere
from RPyG.game_state.state_functions import (
    EncounterType,
    check_for_encounter,
    handle_enemy_encounter,
)
from RPyG.utilities import ensure_type


if TYPE_CHECKING is True:
    from RPyG.constructs import Dungeon


@final
class GameState:
    player_party: PlayerParty
    rounds_without_encounter: int
    _dungeon_progress: int | None
    _progress: int
    _enemy_party: BorrowTrackedResource[EnemyParty]
    _dungeon: BorrowTrackedResource[Dungeon]
    _instance: Self | None = None
    __slots__: tuple[str, ...] = (
        "player_party",
        "_enemy_party",
        "_dungeon",
        "_progress",
        "_dungeon_progress",
        "rounds_without_encounter",
    )

    @classmethod
    def build(cls, player_party: PlayerParty) -> GameState:
        from RPyG.constructs import Dungeon

        ensure_type(player_party, PlayerParty, "player_party")
        return GameState(
            player_party=player_party,
            progress=-1,
            rounds_without_encounter=0,
            dungeon_progress=None,
            enemy_party=BorrowTrackedResource(EnemyParty),
            dungeon=BorrowTrackedResource(Dungeon),
        )

    def __init__(
        self,
        player_party: PlayerParty,
        progress: int,
        rounds_without_encounter: int,
        dungeon_progress: int | None,
        enemy_party: BorrowTrackedResource[EnemyParty],
        dungeon: BorrowTrackedResource[Dungeon],
    ):

        if GameState._instance is None:
            GameState._instance = self
            self.player_party = player_party
            self._progress = progress
            self.rounds_without_encounter = rounds_without_encounter
            self._dungeon_progress = dungeon_progress
            self._enemy_party = enemy_party
            self._dungeon = dungeon
        else:
            raise RuntimeError("GameState already initialized")

    @classmethod
    def get_game_state(cls) -> "GameState":
        if GameState._instance is not None:
            return GameState._instance
        else:
            raise RuntimeError(
                "Attempted to access GameState instance before initialization"
            )

    def validate(self) -> bool:
        if GameState.get_game_state() is self._instance:
            return True
        else:
            return False

    def advance(self) -> None:
        self._progress += 1

    @property
    def progress(self) -> int:
        return self._progress

    # core loop of the whole game
    def play_game(self):
        from RPyG.content import ContentLibrary
        from RPyG.core_io import CoreIO, output_models

        core_io = CoreIO.get_core_io()
        content_library = ContentLibrary.get_library()

        # Check if player is in a dungeon
        if self.dungeon_progress is not None:
            with self.borrow_dungeon() as dungeon:
                dungeon.traverse_dungeon()
            self.reset_dungeon()

        self.rounds_without_encounter = 0
        while self.progress != 100:
            self.advance()
            if self.progress in content_library.story_events.keys():
                core_io.send_output(
                    output_models.EventAfterEmptyMessage(
                        distance=self.rounds_without_encounter
                    )
                )
                content_library.story_events[self.progress].trigger()
            else:
                encounter_type = check_for_encounter()
                if encounter_type is None:
                    self.rounds_without_encounter += 1
                    core_io.send_output(
                        output_models.EmptyDistanceMessage(
                            distance=self.rounds_without_encounter
                        )
                    )
                else:
                    core_io.send_output(
                        output_models.EventAfterEmptyMessage(
                            distance=self.rounds_without_encounter
                        )
                    )
                    match encounter_type:
                        case EncounterType.EnemyEncounter:
                            handle_enemy_encounter()
                        case EncounterType.StandardEncounter:
                            content_library.get_standard_encounter().process_encounter()
                        case EncounterType.DungeonEncounter:
                            self.set_dungeon(content_library.get_standard_dungeon())
                            with self.borrow_dungeon() as dungeon:
                                dungeon.traverse_dungeon()
                            self.reset_dungeon()
                            core_io.interface.save_game_state(self)
                    self.rounds_without_encounter = 1

            if self.player_party.members == []:
                break

        core_io.send_output(
            output_models.GameEndMessage(
                success=self.player_party.members != [],
                post_game_recap=self.player_party.end_game_report(),
            )
        )

    ## Borrow Checked Dungeon Handling

    def borrow_dungeon(self) -> AbstractContextManager[Dungeon]:
        return self._dungeon.borrow_resource()

    @property
    def dungeon_progress(self) -> int | None:
        return self._dungeon_progress

    def set_dungeon(self, dungeon_instance: Dungeon) -> None:
        from RPyG.constructs import Dungeon

        ensure_type(dungeon_instance, Dungeon, "dungeon_instance")
        self._dungeon.load_resource(dungeon_instance)
        # progress can only be set to a non None value by this function
        # Helps avoid racy behavior
        self._dungeon_progress = 0

    def progress_dungeon(self, progress_amount: int) -> None:
        # have to check the _ version to make the type checker happy
        if self._dungeon_progress is None:
            raise RuntimeError()
        # can't be zero, and can't be more than len of the dungeon
        with self.borrow_dungeon() as dungeon:
            if dungeon.length < progress_amount or progress_amount <= 0:
                raise ValueError()
        self._dungeon_progress += progress_amount

    def reset_dungeon(self) -> None:
        self._dungeon.destroy_resource()
        self._dungeon_progress = None

    ## Borrow Checked Enemy Party Handling

    def borrow_enemy_party(self) -> AbstractContextManager[EnemyParty]:
        return self._enemy_party.borrow_resource()

    def set_enemy_party(self, enemy_party_instance: EnemyParty) -> None:
        ensure_type(enemy_party_instance, EnemyParty, "enemy_party_instance")
        self._enemy_party.load_resource(enemy_party_instance)

    def reset_enemy_party(self) -> None:
        self._enemy_party.destroy_resource()
