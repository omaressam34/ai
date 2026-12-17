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

## How to play

- Use the arrow keys to move.
- Collect all eight coins to win.
- Avoid the police. They start chasing after your first valid move.
- Choose Easy, Medium, or Hard to set the chase speed.
- Select **New Game** to generate a new random map.

## A* pathfinding

A* searches for a shortest route through adjacent walkable grid cells. It combines the cost of the path so far with the Manhattan-distance heuristic to the target. Officer 1 chases the player's current position; Officer 2 aims up to four walkable steps ahead in the player's current direction. Walls are included in route planning, and the officers' current paths are drawn on the board.

## Files

- `main.py` — game logic, graphical interface, map generation, and A* search.
- `.gitignore` — excludes Python cache files and common editor settings.

## Notes

The game runs locally, does not use the network, and does not save player data. Click the game window if it does not respond to the arrow keys.
