# -*- coding: utf-8 -*-
"""لعبة الحرامي والشرطي: مطاردة على شبكة باستخدام خوارزمية A*."""

from __future__ import annotations

import heapq
import random
import tkinter as tk
from itertools import count
from typing import Iterator

Cell = tuple[int, int]

ROWS, COLS, CELL_SIZE = 15, 21, 36
START: Cell = (0, 0)
POLICE_START: tuple[Cell, Cell] = ((14, 20), (0, 20))
MONEY_COUNT = 8
WALL_CHANCE = 0.22
SPEEDS = {"سهل": 450, "متوسط": 320, "صعب": 220}
DIRECTIONS = {
    "Up": (-1, 0),
    "Down": (1, 0),
    "Left": (0, -1),
    "Right": (0, 1),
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
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("الحرامي والشرطي")
        root.resizable(False, False)

        toolbar = tk.Frame(root)
        toolbar.pack(pady=(8, 2))
        self.level = tk.StringVar(value="متوسط")
        tk.Button(toolbar, text="لعبة جديدة", command=self.reset, takefocus=False).pack(
            side="left", padx=4
        )
        for name in SPEEDS:
            tk.Radiobutton(
                toolbar,
                text=name,
                value=name,
                variable=self.level,
                takefocus=False,
            ).pack(side="left")

        self.info = tk.Label(root, font=("Arial", 12))
        self.info.pack(pady=2)
        tk.Label(root, text="اتحرك بالأسهم، لمّ الفلوس واهرب من الشرطة").pack(pady=(0, 6))

        self.canvas = tk.Canvas(
            root,
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
            bg="white",
            highlightthickness=0,
        )
        self.canvas.pack(padx=8, pady=(0, 8))
        root.bind("<KeyPress>", self.move)

        self.job: str | None = None
        self.reset()

    def reset(self) -> None:
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None

        self.walls = make_map()
        free_cells = [
            (row, col)
            for row in range(ROWS)
            for col in range(COLS)
            if (row, col) not in self.walls and (row, col) not in (START, *POLICE_START)
        ]
        self.money = set(random.sample(free_cells, MONEY_COUNT))
        self.thief = START
        self.police = list(POLICE_START)
        self.direction = (0, 1)
        self.over = ""
        self.paths: list[list[Cell]] = []
        self.draw()

    def move(self, event: tk.Event) -> None:
        direction = DIRECTIONS.get(event.keysym)
        if direction is None or self.over:
            return

        next_cell = (self.thief[0] + direction[0], self.thief[1] + direction[1])
        if next_cell not in neighbors(self.thief, self.walls):
            return

        self.thief = next_cell
        self.direction = direction
        self.money.discard(next_cell)
        self.check_end_state()
        self.draw()

        # The chase begins after the player's first valid move.
        if self.job is None and not self.over:
            self.schedule_chase()

    def check_end_state(self) -> None:
        if self.thief in self.police:
            self.over = "اتقبض عليك! 🚓"
        elif not self.money:
            self.over = "هربت بالفلوس! 🎉"

    def schedule_chase(self) -> None:
        self.job = self.root.after(SPEEDS[self.level.get()], self.chase)

    def chase(self) -> None:
        self.job = None
        if self.over:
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
        self.canvas.delete("all")
        for row in range(ROWS):
            for col in range(COLS):
                color = "#37474f" if (row, col) in self.walls else "white"
                self.canvas.create_rectangle(
                    col * CELL_SIZE,
                    row * CELL_SIZE,
                    (col + 1) * CELL_SIZE,
                    (row + 1) * CELL_SIZE,
                    fill=color,
                    outline="#ddd",
                )

        for path, color in zip(self.paths, ("#ef5350", "#ab47bc")):
            for row, col in path:
                x = col * CELL_SIZE + CELL_SIZE // 2
                y = row * CELL_SIZE + CELL_SIZE // 2
                self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=color, outline="")

        for cell in self.money:
            self.draw_marker(cell, "#ffca28", "$" )
        self.draw_marker(self.thief, "#212121", "T", "white")
        for position, color in zip(self.police, ("#d32f2f", "#7b1fa2")):
            self.draw_marker(position, color, "P", "white")
        self.info.config(text=f"الفلوس الباقية: {len(self.money)}  {self.over}")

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
            outline="",
        )
        self.canvas.create_text(
            col * CELL_SIZE + CELL_SIZE // 2,
            row * CELL_SIZE + CELL_SIZE // 2,
            text=label,
            fill=text_color,
        )


def main() -> None:
    root = tk.Tk()
    Game(root)
    root.mainloop()


if __name__ == "__main__":
    main()
