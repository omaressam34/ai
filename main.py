# -*- coding: utf-8 -*-
"""A grid-based thief and police chase game powered by A* pathfinding."""

from __future__ import annotations

import argparse
import heapq
import random
import tkinter as tk
from itertools import count
from time import monotonic
from tkinter import messagebox
from typing import Iterator

Cell = tuple[int, int]

ROWS, COLS, CELL_SIZE = 15, 21, 36
START: Cell = (0, 0)
POLICE_START: tuple[Cell, Cell] = ((14, 20), (0, 20))
MONEY_COUNT = 8
WALL_CHANCE = 0.22
SPEEDS = {"Easy": 450, "Medium": 320, "Hard": 220}
COLORS = {
    "background": "#0b1220",
    "panel": "#111c2d",
    "panel_border": "#24354b",
    "cell": "#1b2a3d",
    "cell_border": "#26384d",
    "wall": "#34465e",
    "text": "#edf4ff",
    "muted": "#9eafc5",
    "accent": "#38bdf8",
    "coin": "#fbbf24",
    "player": "#14b8a6",
    "police_1": "#fb7185",
    "police_2": "#a78bfa",
}
DIRECTIONS = {
    "Up": (-1, 0),
    "Down": (1, 0),
    "Left": (0, -1),
    "Right": (0, 1),
}
MOVEMENT_KEYS = {
    **DIRECTIONS,
    "w": DIRECTIONS["Up"],
    "s": DIRECTIONS["Down"],
    "a": DIRECTIONS["Left"],
    "d": DIRECTIONS["Right"],
}


def neighbors(cell: Cell, walls: set[Cell]) -> Iterator[Cell]:
    """Yield walkable cells directly above, below, or beside cell."""
    row, col = cell
    for dr, dc in DIRECTIONS.values():
        neighbor = (row + dr, col + dc)
        if 0 <= neighbor[0] < ROWS and 0 <= neighbor[1] < COLS and neighbor not in walls:
            yield neighbor


def astar(start: Cell, goal: Cell, walls: set[Cell]) -> list[Cell]:
    """Return a shortest path from start to goal, including both endpoints."""
    if start == goal:
        return [start]

    def heuristic(cell: Cell) -> int:
        return abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])

    tie_breaker = count()
    frontier = [(heuristic(start), 0, next(tie_breaker), start)]
    came_from: dict[Cell, Cell] = {}
    cost_so_far = {start: 0}

    while frontier:
        _, cost, _, current = heapq.heappop(frontier)
        if cost != cost_so_far.get(current):
            continue
        if current == goal:
            path = [goal]
            while path[-1] != start:
                path.append(came_from[path[-1]])
            path.reverse()
            return path

        for neighbor in neighbors(current, walls):
            new_cost = cost + 1
            if new_cost >= cost_so_far.get(neighbor, float("inf")):
                continue
            cost_so_far[neighbor] = new_cost
            came_from[neighbor] = current
            heapq.heappush(
                frontier,
                (new_cost + heuristic(neighbor), new_cost, next(tie_breaker), neighbor),
            )

    return []


def ambush_target(thief: Cell, direction: tuple[int, int], walls: set[Cell]) -> Cell:
    """Aim the second officer up to four walkable steps ahead of the thief."""
    target = thief
    for _ in range(4):
        candidate = (target[0] + direction[0], target[1] + direction[1])
        if candidate not in neighbors(target, walls):
            break
        target = candidate
    return target


def nearest_coin_path(start: Cell, coins: set[Cell], walls: set[Cell]) -> list[Cell]:
    """Return a shortest route to a coin, breaking ties by cell coordinates."""
    paths = (astar(start, coin, walls) for coin in coins)
    return min((path for path in paths if path), key=lambda path: (len(path), path[-1]), default=[])


def make_map() -> set[Cell]:
    """Create random walls while keeping every open cell reachable from START."""
    protected = {START, *POLICE_START}
    while True:
        walls = {
            (row, col)
            for row in range(ROWS)
            for col in range(COLS)
            if random.random() < WALL_CHANCE
        } - protected

        reached = {START}
        stack = [START]
        while stack:
            current = stack.pop()
            for neighbor in neighbors(current, walls):
                if neighbor not in reached:
                    reached.add(neighbor)
                    stack.append(neighbor)

        if len(reached) == ROWS * COLS - len(walls):
            return walls


class Game:
    def __init__(self, root: tk.Tk, difficulty: str = "Medium") -> None:
        self.root = root
        root.title("A* Chase | Thief and Police")
        root.configure(bg=COLORS["background"])
        root.resizable(False, False)

        shell = tk.Frame(root, bg=COLORS["background"], padx=16, pady=14)
        shell.pack(expand=True)

        header = tk.Frame(shell, bg=COLORS["background"])
        header.pack(fill="x", pady=(0, 12))
        title_block = tk.Frame(header, bg=COLORS["background"])
        title_block.pack(side="right", anchor="e")
        tk.Label(
            title_block,
            text="Thief and Police",
            font=("Segoe UI", 20, "bold"),
            fg=COLORS["text"],
            bg=COLORS["background"],
        ).pack(anchor="e")
        tk.Label(
            title_block,
            text="A smart chase powered by A* pathfinding",
            font=("Segoe UI", 10),
            fg=COLORS["muted"],
            bg=COLORS["background"],
        ).pack(anchor="e", pady=(2, 0))
        self.new_game_button = tk.Button(
            header,
            text="New Game  ↻",
            command=self.reset,
            takefocus=False,
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["background"],
            bg=COLORS["accent"],
            activebackground="#7dd3fc",
            activeforeground=COLORS["background"],
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2",
        )
        self.new_game_button.pack(side="left", anchor="s")

        toolbar = tk.Frame(
            shell,
            bg=COLORS["panel"],
            highlightbackground=COLORS["panel_border"],
            highlightthickness=1,
            padx=10,
            pady=5,
        )
        toolbar.pack(fill="x", pady=(0, 8))
        tk.Label(
            toolbar,
            text="CHASE SPEED",
            font=("Segoe UI", 9, "bold"),
            fg=COLORS["muted"],
            bg=COLORS["panel"],
        ).pack(side="right", padx=(8, 4))
        self.level = tk.StringVar(value=difficulty)
        for name in SPEEDS:
            tk.Radiobutton(
                toolbar,
                text=name,
                value=name,
                variable=self.level,
                takefocus=False,
                font=("Segoe UI", 9),
                fg=COLORS["text"],
                bg=COLORS["panel"],
                selectcolor="#203650",
                activebackground=COLORS["panel"],
                activeforeground=COLORS["accent"],
                padx=6,
            ).pack(side="right")

        status = tk.Frame(
            shell,
            bg=COLORS["panel"],
            highlightbackground=COLORS["panel_border"],
            highlightthickness=1,
            padx=12,
            pady=8,
        )
        status.pack(fill="x", pady=(0, 8))
        self.info = tk.Label(
            status,
            text="",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text"],
            bg=COLORS["panel"],
            anchor="e",
        )
        self.info.pack(side="right", fill="x", expand=True)
        self.help_label = tk.Label(
            status,
            text="Arrows/WASD: move  •  Space: pause  •  F1: help",
            font=("Segoe UI", 9),
            fg=COLORS["muted"],
            bg=COLORS["panel"],
        )
        self.help_label.pack(side="left", padx=(8, 0))

        self.canvas = tk.Canvas(
            shell,
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
            bg=COLORS["background"],
            highlightthickness=0,
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.click_cell)

        legend = tk.Frame(shell, bg=COLORS["background"])
        legend.pack(fill="x", pady=(9, 0))
        for label, color in (
            ("Player", COLORS["player"]),
            ("Officer 1", COLORS["police_1"]),
            ("Officer 2", COLORS["police_2"]),
            ("Coin", COLORS["coin"]),
            ("Wall", COLORS["wall"]),
        ):
            item = tk.Frame(legend, bg=COLORS["background"])
            item.pack(side="right", padx=(0, 12))
            tk.Label(
                item,
                text="●",
                font=("Segoe UI", 10, "bold"),
                fg=color,
                bg=COLORS["background"],
            ).pack(side="right", padx=(4, 0))
            tk.Label(
                item,
                text=label,
                font=("Segoe UI", 8),
                fg=COLORS["muted"],
                bg=COLORS["background"],
            ).pack(side="right")

        root.bind("<KeyPress>", self.move)

        self.job: str | None = None
        self.show_paths = True
        self.show_grid = True
        self.show_coin_hint = False
        self.fullscreen = False
        self.board_key: tuple[frozenset[Cell], bool] | None = None
        self.reset()

    def reset(self, replay: bool = False) -> None:
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None

        if not replay:
            self.walls = make_map()
            free_cells = [
                (row, col)
                for row in range(ROWS)
                for col in range(COLS)
                if (row, col) not in self.walls and (row, col) not in (START, *POLICE_START)
            ]
            self.initial_money = set(random.sample(free_cells, MONEY_COUNT))
        self.money = self.initial_money.copy()
        self.collected = 0
        self.moves = 0
        self.thief = START
        self.police = list(POLICE_START)
        self.direction = (0, 1)
        self.over = ""
        self.started = False
        self.paused = False
        self.elapsed = 0.0
        self.active_since: float | None = None
        self.paths: list[list[Cell]] = []
        self.draw()

    def move(self, event: tk.Event) -> None:
        if event.keysym in ("plus", "equal", "KP_Add"):
            self.change_speed(1)
            return
        if event.keysym in ("minus", "KP_Subtract"):
            self.change_speed(-1)
            return
        if event.keysym == "F11":
            self.fullscreen = not self.fullscreen
            self.root.attributes("-fullscreen", self.fullscreen)
            return
        if event.keysym == "Escape" and self.fullscreen:
            self.fullscreen = False
            self.root.attributes("-fullscreen", False)
            return
        if event.keysym == "F1":
            self.show_help()
            return
        if event.keysym == "space":
            self.toggle_pause()
            return
        if event.keysym.lower() == "r":
            self.reset()
            return
        if event.keysym.lower() == "b":
            self.reset(replay=True)
            return
        if event.keysym.lower() == "h":
            self.show_paths = not self.show_paths
            self.draw()
            return
        if event.keysym.lower() == "g":
            self.show_grid = not self.show_grid
            self.draw()
            return
        if event.keysym.lower() == "c":
            self.show_coin_hint = not self.show_coin_hint
            self.draw()
            return

        direction = MOVEMENT_KEYS.get(event.keysym) or MOVEMENT_KEYS.get(event.keysym.lower())
        if direction is None or self.over or self.paused:
            return

        next_cell = (self.thief[0] + direction[0], self.thief[1] + direction[1])
        self.move_to(next_cell)

    def click_cell(self, event: tk.Event) -> None:
        cell = (event.y // CELL_SIZE, event.x // CELL_SIZE)
        self.move_to(cell)

    def move_to(self, next_cell: Cell) -> None:
        if self.over or self.paused:
            return
        if next_cell not in neighbors(self.thief, self.walls):
            return

        direction = (next_cell[0] - self.thief[0], next_cell[1] - self.thief[1])
        self.thief = next_cell
        if not self.started:
            self.active_since = monotonic()
        self.started = True
        self.moves += 1
        self.direction = direction
        if next_cell in self.money:
            self.money.remove(next_cell)
            self.collected += 1
        self.check_end_state()
        self.draw()

        # The chase begins after the player's first valid move.
        if self.job is None and not self.over:
            self.schedule_chase()

    def check_end_state(self) -> None:
        if self.thief in self.police:
            self.over = "Caught! The police got you."
        elif not self.money:
            self.over = "You escaped with all the coins!"
        if self.over:
            self.stop_clock()

    def stop_clock(self) -> None:
        if self.active_since is not None:
            self.elapsed += monotonic() - self.active_since
            self.active_since = None

    def elapsed_seconds(self) -> int:
        running = monotonic() - self.active_since if self.active_since is not None else 0
        return int(self.elapsed + running)

    def toggle_pause(self) -> None:
        if self.over:
            return
        self.paused = not self.paused
        if self.paused:
            self.stop_clock()
        elif self.started:
            self.active_since = monotonic()
        if self.paused and self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None
        elif not self.paused and self.started:
            self.schedule_chase()
        self.draw()

    def change_speed(self, step: int) -> None:
        levels = list(SPEEDS)
        index = max(0, min(len(levels) - 1, levels.index(self.level.get()) + step))
        self.level.set(levels[index])
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None
            if not self.paused and not self.over:
                self.schedule_chase()

    def show_help(self) -> None:
        resume_after_help = not self.paused and not self.over
        if resume_after_help:
            self.toggle_pause()
        try:
            messagebox.showinfo(
                "Game Controls",
                "Move: arrow keys, WASD, or click a neighboring cell\n"
                "Pause or resume: Space\n"
                "Restart: R\n"
                "Show or hide paths: H\n"
                "Show or hide grid lines: G\n"
                "Show or hide nearest coin route: C\n"
                "Toggle fullscreen: F11\n"
                "Change chase speed: + or -\n"
                "Help: F1\n\n"
                "Collect every coin and avoid the officers.",
                parent=self.root,
            )
        finally:
            if resume_after_help:
                self.toggle_pause()

    def schedule_chase(self) -> None:
        self.job = self.root.after(SPEEDS[self.level.get()], self.chase)

    def chase(self) -> None:
        self.job = None
        if self.over or self.paused:
            return

        targets = [self.thief, ambush_target(self.thief, self.direction, self.walls)]
        self.paths = []
        for index, position in enumerate(self.police):
            path = astar(position, targets[index], self.walls)
            if len(path) < 2:
                path = astar(position, self.thief, self.walls)
            if len(path) > 1:
                self.police[index] = path[1]
            self.paths.append(path[1:])
            self.check_end_state()
            if self.over:
                break

        self.draw()
        if not self.over:
            self.schedule_chase()

    def draw(self) -> None:
        self.canvas.delete("dynamic")
        board_key = (frozenset(self.walls), self.show_grid)
        if board_key != self.board_key:
            self.canvas.delete("board")
            for row in range(ROWS):
                for col in range(COLS):
                    color = COLORS["wall"] if (row, col) in self.walls else COLORS["cell"]
                    self.canvas.create_rectangle(
                        col * CELL_SIZE,
                        row * CELL_SIZE,
                        (col + 1) * CELL_SIZE,
                        (row + 1) * CELL_SIZE,
                        fill=color,
                        outline=COLORS["background"] if self.show_grid else color,
                        tags="board",
                    )
            self.board_key = board_key

        if self.show_coin_hint and self.money:
            route = nearest_coin_path(self.thief, self.money, self.walls)
            for first, second in zip(route, route[1:]):
                self.canvas.create_line(
                    first[1] * CELL_SIZE + CELL_SIZE // 2,
                    first[0] * CELL_SIZE + CELL_SIZE // 2,
                    second[1] * CELL_SIZE + CELL_SIZE // 2,
                    second[0] * CELL_SIZE + CELL_SIZE // 2,
                    fill="#84cc16",
                    width=3,
                    dash=(3, 4),
                    tags="dynamic",
                )

        visible_paths = self.paths if self.show_paths else []
        for path, color in zip(visible_paths, (COLORS["police_1"], COLORS["police_2"])):
            for first, second in zip(path, path[1:]):
                x0 = first[1] * CELL_SIZE + CELL_SIZE // 2
                y0 = first[0] * CELL_SIZE + CELL_SIZE // 2
                x1 = second[1] * CELL_SIZE + CELL_SIZE // 2
                y1 = second[0] * CELL_SIZE + CELL_SIZE // 2
                self.canvas.create_line(x0, y0, x1, y1, fill=color, width=3, dash=(4, 3), tags="dynamic")
            for row, col in path:
                x = col * CELL_SIZE + CELL_SIZE // 2
                y = row * CELL_SIZE + CELL_SIZE // 2
                self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=color, outline="", tags="dynamic")

        for cell in self.money:
            self.draw_marker(cell, COLORS["coin"], "$", "#422006")
        self.draw_marker(self.thief, COLORS["player"], "T", "#042f2e")
        for position, color, label in zip(
            self.police,
            (COLORS["police_1"], COLORS["police_2"]),
            ("P1", "P2"),
        ):
            self.draw_marker(position, color, label, "#3f1020")
        status_text = self.over or ("Paused. Press Space to resume" if self.paused else "Collect coins and watch the chase paths")
        minutes, seconds = divmod(self.elapsed_seconds(), 60)
        self.info.config(text=f"{status_text}  |  Coins: {self.collected}/{MONEY_COUNT}  |  Moves: {self.moves}  |  {minutes:02}:{seconds:02}")

    def draw_marker(
        self, cell: Cell, color: str, label: str, text_color: str = "black"
    ) -> None:
        row, col = cell
        self.canvas.create_oval(
            col * CELL_SIZE + 5,
            row * CELL_SIZE + 5,
            (col + 1) * CELL_SIZE - 5,
            (row + 1) * CELL_SIZE - 5,
            fill=color,
            outline="#ffffff",
            width=1,
            tags="dynamic",
        )
        self.canvas.create_text(
            col * CELL_SIZE + CELL_SIZE // 2,
            row * CELL_SIZE + CELL_SIZE // 2,
            text=label,
            fill=text_color,
            tags="dynamic",
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Play Thief and Police.")
    parser.add_argument("--seed", type=int, help="Use a reproducible sequence of maps.")
    parser.add_argument("--difficulty", choices=SPEEDS, default="Medium", help="Initial chase speed.")
    args = parser.parse_args()
    if args.seed is not None:
        random.seed(args.seed)
    root = tk.Tk()
    Game(root, difficulty=args.difficulty)
    root.mainloop()


if __name__ == "__main__":
    main()
