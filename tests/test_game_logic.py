import random
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import main


class PathfindingTests(unittest.TestCase):
    def test_nearest_coin_path_breaks_ties_by_coordinate(self):
        path = main.nearest_coin_path((1, 1), {(1, 0), (0, 1)}, set())
        self.assertEqual(path, [(1, 1), (0, 1)])

    def test_nearest_coin_path_ignores_unreachable_coins(self):
        walls = {(row, 1) for row in range(main.ROWS)}
        self.assertEqual(main.nearest_coin_path((0, 0), {(0, 2)}, walls), [])

    def test_start_equal_to_goal_returns_single_cell(self):
        self.assertEqual(main.astar((2, 3), (2, 3), set()), [(2, 3)])

    def test_astar_returns_shortest_valid_path(self):
        walls = {(1, 1), (1, 2), (1, 3)}
        path = main.astar((0, 0), (2, 4), walls)
        self.assertTrue(path)
        self.assertEqual(path[0], (0, 0))
        self.assertEqual(path[-1], (2, 4))
        self.assertEqual(len(path) - 1, 6)
        self.assertTrue(all(b in main.neighbors(a, walls) for a, b in zip(path, path[1:])))

    def test_astar_reports_unreachable_goal(self):
        walls = {(row, 1) for row in range(main.ROWS)}
        self.assertEqual(main.astar((0, 0), (0, 2), walls), [])

    def test_random_maps_are_connected_and_keep_start_cells_open(self):
        for seed in range(20):
            with self.subTest(seed=seed):
                random.seed(seed)
                walls = main.make_map()
                self.assertTrue({main.START, *main.POLICE_START}.isdisjoint(walls))
                open_cells = {
                    (row, col)
                    for row in range(main.ROWS)
                    for col in range(main.COLS)
                    if (row, col) not in walls
                }
                reached = {main.START}
                stack = [main.START]
                while stack:
                    cell = stack.pop()
                    for neighbor in main.neighbors(cell, walls):
                        if neighbor not in reached:
                            reached.add(neighbor)
                            stack.append(neighbor)
                self.assertEqual(reached, open_cells)


class GameBehaviorTests(unittest.TestCase):
    def test_click_maps_pixels_to_grid_cell(self):
        game = main.Game.__new__(main.Game)
        game.move_to = Mock()
        game.click_cell(SimpleNamespace(x=main.CELL_SIZE * 3 + 2, y=main.CELL_SIZE * 2 + 1))
        game.move_to.assert_called_once_with((2, 3))

    def test_wasd_keys_match_arrow_directions(self):
        for key, arrow in {"w": "Up", "a": "Left", "s": "Down", "d": "Right"}.items():
            self.assertEqual(main.MOVEMENT_KEYS[key], main.DIRECTIONS[arrow])

    def test_pause_cancels_and_resume_schedules_chase(self):
        game = main.Game.__new__(main.Game)
        game.over = ""
        game.paused = False
        game.started = True
        game.job = "pending"
        game.elapsed = 0.0
        game.active_since = None
        game.root = Mock()
        game.draw = Mock()
        game.schedule_chase = Mock()
        game.toggle_pause()
        self.assertTrue(game.paused)
        game.root.after_cancel.assert_called_once_with("pending")
        self.assertIsNone(game.job)
        game.toggle_pause()
        self.assertFalse(game.paused)
        game.schedule_chase.assert_called_once_with()

    def test_stopped_clock_excludes_paused_time(self):
        game = main.Game.__new__(main.Game)
        game.elapsed = 0.0
        game.active_since = 10.0
        with patch("main.monotonic", return_value=15.0):
            game.stop_clock()
        with patch("main.monotonic", return_value=100.0):
            self.assertEqual(game.elapsed_seconds(), 5)

    def test_ambush_target_moves_ahead_and_stops_at_wall(self):
        walls = {(0, 3)}
        self.assertEqual(main.ambush_target((0, 0), (0, 1), walls), (0, 2))

    def test_game_has_three_speed_levels(self):
        self.assertEqual(set(main.SPEEDS), {"Easy", "Medium", "Hard"})
        self.assertLess(main.SPEEDS["Hard"], main.SPEEDS["Medium"])
        self.assertLess(main.SPEEDS["Medium"], main.SPEEDS["Easy"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
