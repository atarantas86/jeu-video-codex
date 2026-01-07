import random
from dataclasses import dataclass, field
from typing import List, Tuple


Position = Tuple[int, int]


def clamp(value: int, minimum: int, maximum: int) -> int:
    """Clamp *value* between *minimum* and *maximum* inclusive."""
    return max(minimum, min(value, maximum))


@dataclass
class World:
    size: int = 5
    treasure: Position = field(init=False)
    hazards: List[Position] = field(init=False)
    player: Position = field(init=False, default=(0, 0))
    discovered: List[Position] = field(default_factory=lambda: [(0, 0)])

    def __post_init__(self) -> None:
        occupied = {(0, 0)}
        self.treasure = self._random_free_tile(occupied)
        occupied.add(self.treasure)
        self.hazards = [self._random_free_tile(occupied) for _ in range(3)]

    def _random_free_tile(self, occupied: set[Position]) -> Position:
        while True:
            candidate = (random.randrange(self.size), random.randrange(self.size))
            if candidate not in occupied:
                return candidate

    def move_player(self, delta: Position) -> None:
        row, col = self.player
        d_row, d_col = delta
        next_row = clamp(row + d_row, 0, self.size - 1)
        next_col = clamp(col + d_col, 0, self.size - 1)
        self.player = (next_row, next_col)
        if self.player not in self.discovered:
            self.discovered.append(self.player)

    def is_treasure_found(self) -> bool:
        return self.player == self.treasure

    def is_on_hazard(self) -> bool:
        return self.player in self.hazards

    def render(self, reveal_all: bool = False) -> str:
        rows: List[str] = []
        for row in range(self.size):
            tiles: List[str] = []
            for col in range(self.size):
                pos = (row, col)
                if pos == self.player:
                    tiles.append("P")
                elif reveal_all or pos in self.discovered:
                    if pos == self.treasure:
                        tiles.append("T")
                    elif pos in self.hazards:
                        tiles.append("X")
                    else:
                        tiles.append(".")
                else:
                    tiles.append("?")
            rows.append(" ".join(tiles))
        return "\n".join(rows)


class Game:
    def __init__(self, size: int = 5) -> None:
        self.world = World(size=size)
        self.running = True

    def intro(self) -> str:
        return (
            "Bienvenue dans Chasse au Trésor !\n"
            "Vous êtes P, le trésor est T et les pièges sont X.\n"
            "Utilisez Z/Q/S/D pour vous déplacer, M pour afficher la carte, R pour recommencer, Q pour quitter.\n"
        )

    def handle_input(self, command: str) -> str:
        command = command.lower().strip()
        if command == "q":
            self.running = False
            return "Merci d'avoir joué !"
        if command == "r":
            self.world = World(size=self.world.size)
            return "Nouvelle partie !"\
                f"\n{self.world.render()}"
        if command == "m":
            return self.world.render()

        moves = {
            "z": (-1, 0),
            "s": (1, 0),
            "q": (0, -1),
            "d": (0, 1),
        }
        if command not in moves:
            return "Commande inconnue. Utilisez Z/Q/S/D, M, R ou Q."

        self.world.move_player(moves[command])
        if self.world.is_on_hazard():
            self.running = False
            return "Vous êtes tombé dans un piège !\n" + self.world.render(reveal_all=True)
        if self.world.is_treasure_found():
            self.running = False
            return "Trésor trouvé ! Bravo !\n" + self.world.render(reveal_all=True)

        return self.world.render()

    def loop(self) -> None:
        print(self.intro())
        print(self.world.render())
        while self.running:
            try:
                command = input("> ")
            except EOFError:
                break
            feedback = self.handle_input(command)
            print(feedback)


if __name__ == "__main__":
    Game().loop()
