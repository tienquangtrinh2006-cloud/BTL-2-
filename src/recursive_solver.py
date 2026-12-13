# module cai dat phuong phap giai de quy va ham so sanh voi tim kiem trang thai
import time
from typing import List

from src.state import HanoiState, Move
from src.search_algorithms import SolveResult, solve_bfs, solve_dfs, solve_astar


def theoretical_min_steps(num_disks: int) -> int:
    # cong thuc so buoc toi thieu ly thuyet cua thap ha noi: T(n) = 2^n - 1
    if num_disks <= 0:
        return 0
    return (1 << num_disks) - 1


def solve_recursive(
    num_disks: int,
    source: int = 0,
    auxiliary: int = 1,
    target: int = 2,
) -> SolveResult:
    # giai thap ha noi bang phuong phap de quy kinh dien:
    # B1: chuyen n-1 dia tu coc nguon sang coc trung gian
    # B2: chuyen dia lon nhat thu n tu coc nguon sang coc dich
    # B3: chuyen n-1 dia tu coc trung gian sang coc dich
    if num_disks <= 0:
        raise ValueError("So luong dia phai lon hon hoac bang 1")

    start_time = time.perf_counter()
    moves: List[Move] = []
    # dem so loi goi de quy va do sau ngan xep toi da de so sanh chi phi
    recursive_calls = 0
    max_depth = 0

    def _hanoi(n: int, src: int, aux: int, dst: int, depth: int) -> None:
        nonlocal recursive_calls, max_depth
        recursive_calls += 1
        if depth > max_depth:
            max_depth = depth

        if n == 1:
            moves.append(Move(from_peg=src, to_peg=dst, disk=1))
            return

        _hanoi(n - 1, src, dst, aux, depth + 1)
        moves.append(Move(from_peg=src, to_peg=dst, disk=n))
        _hanoi(n - 1, aux, src, dst, depth + 1)

    _hanoi(num_disks, source, auxiliary, target, 1)
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    optimal_steps = theoretical_min_steps(num_disks)

    return SolveResult(
        algorithm="De quy",
        num_disks=num_disks,
        moves=moves,
        num_steps=len(moves),
        states_explored=recursive_calls,
        max_frontier=max_depth,
        execution_time_ms=elapsed_ms,
        is_optimal=(len(moves) == optimal_steps),
        solved=True,
    )


def verify_solution(num_disks: int, moves: List[Move]) -> bool:
    # mo phong lai tung buoc di de kiem tra chuoi hanh dong co hop le va toi dich khong
    state = HanoiState.create_initial(num_disks)
    goal = HanoiState.create_goal(num_disks)
    for move in moves:
        if not state.can_move(move.from_peg, move.to_peg):
            return False
        next_state, applied_move = state.apply_move(move.from_peg, move.to_peg)
        if applied_move.disk != move.disk:
            return False
        state = next_state
    return state == goal


def compare_methods(num_disks: int) -> List[SolveResult]:
    # chay tat ca 4 phuong phap tren cung mot gia tri n de so sanh truc tiep
    return [
        solve_recursive(num_disks),
        solve_astar(num_disks),
        solve_bfs(num_disks),
        solve_dfs(num_disks),
    ]
