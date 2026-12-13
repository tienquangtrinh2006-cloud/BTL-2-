# bo unit test kiem tra tinh dung dan cua trang thai, phep toan va cac thuat toan
import unittest

from src.state import HanoiState, load_knowledge_base
from src.search_algorithms import (
    heuristic_largest_misplaced,
    solve_bfs,
    solve_dfs,
    solve_astar,
)
from src.recursive_solver import solve_recursive, theoretical_min_steps, verify_solution


class TestHanoiSystem(unittest.TestCase):
    def test_initial_and_goal_states(self):
        # kiem tra khoi tao trang thai dau va trang thai dich
        start = HanoiState.create_initial(3)
        goal = HanoiState.create_goal(3)
        self.assertEqual(start.pegs, ((3, 2, 1), (), ()))
        self.assertEqual(goal.pegs, ((), (), (3, 2, 1)))
        self.assertTrue(start.is_valid())
        self.assertTrue(goal.is_goal())
        self.assertFalse(start.is_goal())

    def test_invalid_disk_count_raises(self):
        # kiem tra nem loi khi so dia <= 0
        with self.assertRaises(ValueError):
            HanoiState.create_initial(0)
        with self.assertRaises(ValueError):
            solve_bfs(0)
        with self.assertRaises(ValueError):
            solve_recursive(-1)

    def test_move_rules_and_constraints(self):
        # kiem tra luat khong duoc dat dia lon len tren dia nho
        state = HanoiState.create_initial(3)
        self.assertTrue(state.can_move(0, 2))
        self.assertFalse(state.can_move(1, 2))  # coc B dang rong

        next_state, move = state.apply_move(0, 2)
        self.assertEqual(move.disk, 1)
        # coc A dinh la 2, coc C dinh la 1 -> khong the chuyen 2 sang C
        self.assertFalse(next_state.can_move(0, 2))
        self.assertTrue(next_state.can_move(0, 1))

    def test_knowledge_base_sample_states(self):
        # kiem tra cac trang thai mau trong file co so tri thuc
        kb = load_knowledge_base()
        for sample in kb["sample_states"]:
            st = HanoiState.from_lists(sample["pegs"])
            self.assertEqual(st.is_valid(), sample["expected_valid"], sample["name"])

    def test_all_solvers_validity_and_optimality(self):
        # kiem tra ca 4 thuat toan tren n = 1..5
        for n in range(1, 6):
            expected_opt = theoretical_min_steps(n)

            res_rec = solve_recursive(n)
            res_bfs = solve_bfs(n)
            res_astar = solve_astar(n)
            res_dfs = solve_dfs(n)

            # tat ca deu phai tim ra chuoi nuoc di hop le toi dich
            for res in (res_rec, res_bfs, res_astar, res_dfs):
                self.assertTrue(res.solved)
                self.assertTrue(verify_solution(n, res.moves), f"{res.algorithm} sai o n={n}")

            # De quy, BFS, A* phai luon dat so buoc toi uu 2^n - 1
            self.assertEqual(res_rec.num_steps, expected_opt)
            self.assertEqual(res_bfs.num_steps, expected_opt)
            self.assertEqual(res_astar.num_steps, expected_opt)
            self.assertGreaterEqual(res_dfs.num_steps, expected_opt)

    def test_astar_heuristic_admissible(self):
        # kiem tra heuristic khong bao gio vuot qua chi phi thuc te den dich
        for n in range(1, 5):
            res = solve_recursive(n)
            state = HanoiState.create_initial(n)
            total = len(res.moves)
            for idx, move in enumerate(res.moves):
                remaining = total - idx
                self.assertLessEqual(heuristic_largest_misplaced(state), remaining)
                state, _ = state.apply_move(move.from_peg, move.to_peg)
            self.assertEqual(heuristic_largest_misplaced(state), 0)


if __name__ == "__main__":
    unittest.main()
