# module cai dat cac thuat toan tim kiem trang thai: BFS, DFS va A*
from collections import deque
from dataclasses import dataclass
import heapq
import time
from typing import Dict, List, Optional, Tuple

from src.state import HanoiState, Move


@dataclass
class SolveResult:
    # ket qua tra ve chung cho moi thuat toan giai thap ha noi
    algorithm: str
    num_disks: int
    moves: List[Move]
    num_steps: int
    states_explored: int
    max_frontier: int
    execution_time_ms: float
    is_optimal: bool
    solved: bool = True


def _reconstruct_path(
    parent_map: Dict[HanoiState, Tuple[Optional[HanoiState], Optional[Move]]],
    goal_state: HanoiState,
) -> List[Move]:
    # truy vet nguoc tu trang thai dich ve trang thai dau de lay chuoi hanh dong
    moves: List[Move] = []
    curr: Optional[HanoiState] = goal_state
    while curr is not None:
        prev_state, move = parent_map[curr]
        if move is not None:
            moves.append(move)
        curr = prev_state
    moves.reverse()
    return moves


def heuristic_misplaced_count(state: HanoiState, goal_peg: int = 2) -> int:
    # heuristic don gian: dem so dia chua nam o coc dich
    return state.num_disks - len(state.pegs[goal_peg])


def heuristic_largest_misplaced(state: HanoiState, goal_peg: int = 2) -> int:
    # heuristic manh hon va van chap nhan duoc (admissible):
    # tim dia lon nhat k chua nam o coc dich, khi do can it nhat 2^(k-1) buoc
    # de dua dia k sang coc dich va chuyen lai k-1 dia nho hon len tren no
    max_misplaced = 0
    for peg_idx, peg in enumerate(state.pegs):
        if peg_idx == goal_peg:
            continue
        if peg:
            # dia o day coc (peg[0]) luon la dia lon nhat tren coc do
            if peg[0] > max_misplaced:
                max_misplaced = peg[0]
    if max_misplaced == 0:
        return 0
    return 1 << (max_misplaced - 1)


def solve_bfs(num_disks: int) -> SolveResult:
    # giai bai toan bang tim kiem theo chieu rong (BFS)
    # dam bao tim duoc duong di ngan nhat (2^n - 1 buoc)
    if num_disks <= 0:
        raise ValueError("So luong dia phai lon hon hoac bang 1")
    start_time = time.perf_counter()
    start_state = HanoiState.create_initial(num_disks)
    goal_state = HanoiState.create_goal(num_disks)

    queue = deque([start_state])
    parent_map: Dict[HanoiState, Tuple[Optional[HanoiState], Optional[Move]]] = {
        start_state: (None, None)
    }

    states_explored = 0
    max_frontier = 1

    while queue:
        if len(queue) > max_frontier:
            max_frontier = len(queue)

        current = queue.popleft()
        states_explored += 1

        if current == goal_state:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            moves = _reconstruct_path(parent_map, current)
            optimal_steps = (1 << num_disks) - 1
            return SolveResult(
                algorithm="BFS",
                num_disks=num_disks,
                moves=moves,
                num_steps=len(moves),
                states_explored=states_explored,
                max_frontier=max_frontier,
                execution_time_ms=elapsed_ms,
                is_optimal=(len(moves) == optimal_steps),
                solved=True,
            )

        for move, next_state in current.get_successors():
            if next_state not in parent_map:
                parent_map[next_state] = (current, move)
                queue.append(next_state)

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    return SolveResult(
        algorithm="BFS",
        num_disks=num_disks,
        moves=[],
        num_steps=0,
        states_explored=states_explored,
        max_frontier=max_frontier,
        execution_time_ms=elapsed_ms,
        is_optimal=False,
        solved=False,
    )


def solve_dfs(num_disks: int) -> SolveResult:
    # giai bai toan bang tim kiem theo chieu sau (DFS) co danh dau trang thai da tham
    # khong dam bao toi uu ve so buoc, dung de so sanh voi BFS va A*
    if num_disks <= 0:
        raise ValueError("So luong dia phai lon hon hoac bang 1")
    start_time = time.perf_counter()
    start_state = HanoiState.create_initial(num_disks)
    goal_state = HanoiState.create_goal(num_disks)

    stack = [start_state]
    parent_map: Dict[HanoiState, Tuple[Optional[HanoiState], Optional[Move]]] = {
        start_state: (None, None)
    }

    states_explored = 0
    max_frontier = 1

    while stack:
        if len(stack) > max_frontier:
            max_frontier = len(stack)

        current = stack.pop()
        states_explored += 1

        if current == goal_state:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            moves = _reconstruct_path(parent_map, current)
            optimal_steps = (1 << num_disks) - 1
            return SolveResult(
                algorithm="DFS",
                num_disks=num_disks,
                moves=moves,
                num_steps=len(moves),
                states_explored=states_explored,
                max_frontier=max_frontier,
                execution_time_ms=elapsed_ms,
                is_optimal=(len(moves) == optimal_steps),
                solved=True,
            )

        for move, next_state in current.get_successors():
            if next_state not in parent_map:
                parent_map[next_state] = (current, move)
                stack.append(next_state)

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    return SolveResult(
        algorithm="DFS",
        num_disks=num_disks,
        moves=[],
        num_steps=0,
        states_explored=states_explored,
        max_frontier=max_frontier,
        execution_time_ms=elapsed_ms,
        is_optimal=False,
        solved=False,
    )


def solve_astar(num_disks: int) -> SolveResult:
    # giai bai toan bang thuat toan A* voi ham f(n) = g(n) + h(n)
    # h(n) la heuristic_largest_misplaced (admissible nen dam bao loi giai toi uu)
    if num_disks <= 0:
        raise ValueError("So luong dia phai lon hon hoac bang 1")
    start_time = time.perf_counter()
    start_state = HanoiState.create_initial(num_disks)
    goal_state = HanoiState.create_goal(num_disks)

    # them bien dem tie_breaker de tranh loi so sanh truc tiep 2 HanoiState khi f va g bang nhau
    tie_breaker = 0
    start_h = heuristic_largest_misplaced(start_state)
    open_heap: List[Tuple[int, int, int, HanoiState]] = [
        (start_h, 0, tie_breaker, start_state)
    ]
    g_score: Dict[HanoiState, int] = {start_state: 0}
    parent_map: Dict[HanoiState, Tuple[Optional[HanoiState], Optional[Move]]] = {
        start_state: (None, None)
    }
    closed_set = set()

    states_explored = 0
    max_frontier = 1

    while open_heap:
        if len(open_heap) > max_frontier:
            max_frontier = len(open_heap)

        _, curr_g, _, current = heapq.heappop(open_heap)
        if current in closed_set:
            continue
        closed_set.add(current)
        states_explored += 1

        if current == goal_state:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            moves = _reconstruct_path(parent_map, current)
            optimal_steps = (1 << num_disks) - 1
            return SolveResult(
                algorithm="A*",
                num_disks=num_disks,
                moves=moves,
                num_steps=len(moves),
                states_explored=states_explored,
                max_frontier=max_frontier,
                execution_time_ms=elapsed_ms,
                is_optimal=(len(moves) == optimal_steps),
                solved=True,
            )

        for move, next_state in current.get_successors():
            if next_state in closed_set:
                continue
            tentative_g = curr_g + 1
            if tentative_g < g_score.get(next_state, float("inf")):
                g_score[next_state] = tentative_g
                parent_map[next_state] = (current, move)
                f_score = tentative_g + heuristic_largest_misplaced(next_state)
                tie_breaker += 1
                heapq.heappush(open_heap, (f_score, tentative_g, tie_breaker, next_state))

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    return SolveResult(
        algorithm="A*",
        num_disks=num_disks,
        moves=[],
        num_steps=0,
        states_explored=states_explored,
        max_frontier=max_frontier,
        execution_time_ms=elapsed_ms,
        is_optimal=False,
        solved=False,
    )
