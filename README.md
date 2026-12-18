# Thief and Police

A small Python game where the player collects coins on a grid while two police officers pursue them using the **A\*** pathfinding algorithm.

The game includes a dark interface, randomly generated connected maps, adjustable chase speeds, a live coin counter, and visual hints for the officers' planned paths.

## Requirements

- Windows 10 or later.
- Python 3.10 or later with Tcl/Tk support.
- No third-party Python packages are required.

## Run

Open PowerShell or Command Prompt in the project folder and run:

```powershell
python main.py
```

If the `python` command is not recognized, install Python with Tcl/Tk support, then reopen the terminal.

To reproduce a sequence of random maps, provide a seed when starting the game.

```powershell
python main.py --seed 42
```

Set the initial chase speed from the command line with `python main.py --difficulty Hard`. Available values are `Easy`, `Medium`, and `Hard`.

## How to play

- Use the arrow keys or **W**, **A**, **S**, **D** to move.
- You can also click a neighboring open cell to move one step.
- Collect all eight coins to win.
- Avoid the police. They start chasing after your first valid move.
- Choose Easy, Medium, or Hard to set the chase speed.
- Press **+** or **-** to change the chase speed from the keyboard.
- Select **New Game** to generate a new random map.
- Press **R** to restart immediately from the keyboard.
- Press **B** to replay the current map with the same walls and coins.
- Press **H** to show or hide the officers' planned paths.
- Press **G** to show or hide the grid lines.
- Press **C** to show or hide a route to the nearest coin by path length. Equal-length routes to different coins are resolved by grid coordinates.
- Press **Space** to pause or resume the chase.
- Press **F1** to open the controls and game instructions.
- Press **F11** to toggle fullscreen. Press **Escape** to leave fullscreen.
- The status bar tracks valid moves and collected coins for the current game.
- The play timer starts on the first move and excludes paused time.

## A* pathfinding

A* searches for a shortest route through adjacent walkable grid cells. It combines the cost of the path so far with the Manhattan-distance heuristic to the target. Officer 1 chases the player's current position; Officer 2 aims up to four walkable steps ahead in the player's current direction. Walls are included in route planning, and the officers' current paths are drawn on the board.

### Example calculation

For a target at `(2, 3)` and a candidate cell at `(1, 1)`, the Manhattan distance is `|2 - 1| + |3 - 1| = 3`. If the officer has already taken two steps to reach that candidate, its A* score is `f = g + h = 2 + 3 = 5`. The search prioritizes lower scores while checking walls before adding neighboring cells.

## Files

- `main.py` — game logic, graphical interface, map generation, and A* search.
- `tests/test_game_logic.py` — repeatable tests for pathfinding, map connectivity, pursuit targeting, and difficulty settings.
- `docs/AI_Project_Report.pdf` — course report covering the idea, algorithms, design, operation, input/output samples, and test results.
- `docs/screenshots/gameplay.png` — screenshot captured from the running game.
- `tools/generate_report.py` — script used to generate the PDF report.
- `.gitignore` — excludes Python cache files and common editor settings.

## Gameplay screenshot

![Thief and Police gameplay showing A* pursuit paths](docs/screenshots/gameplay.png)

## Run the tests

From the project folder, run:

```powershell
python -m unittest discover -s tests -v
```

The game itself uses only the Python standard library. To regenerate the PDF report, install the report-generation dependencies with `python -m pip install -r tools/requirements.txt`, then run `python tools/generate_report.py`.

## Submission package

The RAR archive `AI_Project_Submission.rar` contains the runnable source, report, screenshot, and tests.

## Notes

The game runs locally, does not use the network, and does not save player data. Click the game window if it does not respond to the arrow keys.
