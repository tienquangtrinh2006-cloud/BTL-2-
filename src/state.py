# module bieu dien trang thai cua cac dia tren 3 coc va cac phep toan chuyen dia
from dataclasses import dataclass
from typing import List, Tuple
import json
from pathlib import Path

# ten 3 coc mac dinh: A la coc nguon, B la coc trung gian, C la coc dich
PEG_NAMES = ("A", "B", "C")


@dataclass(frozen=True)
class Move:
    # luu thong tin 1 buoc di chuyen dia
    from_peg: int
    to_peg: int
    disk: int

    def __str__(self) -> str:
        return f"Dia {self.disk}: {PEG_NAMES[self.from_peg]} -> {PEG_NAMES[self.to_peg]}"


@dataclass(frozen=True)
class HanoiState:
    # moi coc la 1 tuple cac so nguyen theo thu tu tu day len dinh
    # vi du: (3, 2, 1) nghia la dia 3 o duoi cung, dia 1 o tren dinh
    pegs: Tuple[Tuple[int, ...], Tuple[int, ...], Tuple[int, ...]]

    @classmethod
    def create_initial(cls, num_disks: int) -> "HanoiState":
        # khoi tao trang thai ban dau: tat ca dia nam o coc A (index 0)
        if num_disks <= 0:
            raise ValueError("So luong dia phai lon hon hoac bang 1")
        initial_peg = tuple(range(num_disks, 0, -1))
        return cls((initial_peg, (), ()))

    @classmethod
    def create_goal(cls, num_disks: int) -> "HanoiState":
        # khoi tao trang thai dich: tat ca dia nam o coc C (index 2)
        if num_disks <= 0:
            raise ValueError("So luong dia phai lon hon hoac bang 1")
        goal_peg = tuple(range(num_disks, 0, -1))
        return cls(((), (), goal_peg))

    @classmethod
    def from_lists(cls, pegs_list: List[List[int]]) -> "HanoiState":
        # chuyen tu list (thuong doc tu json) sang HanoiState bat bien
        return cls((tuple(pegs_list[0]), tuple(pegs_list[1]), tuple(pegs_list[2])))

    @property
    def num_disks(self) -> int:
        # tong so dia trong trang thai hien tai
        return sum(len(peg) for peg in self.pegs)

    def is_valid(self) -> bool:
        # kiem tra tinh hop le cua trang thai:
        # 1. phai co dung 3 coc
        # 2. tren moi coc, dia duoi phai lon hon dia tren (giam dan tu day len dinh)
        # 3. khong co dia bi trung lap va tap dia phai lien tuc tu 1..n
        if len(self.pegs) != 3:
            return False
        seen_disks = []
        for peg in self.pegs:
            for i in range(len(peg) - 1):
                if peg[i] <= peg[i + 1]:
                    return False
            seen_disks.extend(peg)
        if not seen_disks:
            return False
        return sorted(seen_disks) == list(range(1, len(seen_disks) + 1))

    def is_goal(self, goal_peg_idx: int = 2) -> bool:
        # kiem tra xem tat ca dia da chuyen sang coc dich chua
        total = self.num_disks
        return len(self.pegs[goal_peg_idx]) == total

    def can_move(self, from_peg: int, to_peg: int) -> bool:
        # kiem tra dieu kien hop le cua phep toan chuyen dia tu from_peg sang to_peg
        # dieu kien 1: chi so coc nam trong 0..2 va 2 coc phai khac nhau
        if from_peg == to_peg or not (0 <= from_peg < 3 and 0 <= to_peg < 3):
            return False
        # dieu kien 2: coc nguon phai co it nhat 1 dia
        if not self.pegs[from_peg]:
            return False
        # dieu kien 3: coc dich rong hoac dia dinh coc dich lon hon dia dinh coc nguon
        moving_disk = self.pegs[from_peg][-1]
        if self.pegs[to_peg] and self.pegs[to_peg][-1] < moving_disk:
            return False
        return True

    def apply_move(self, from_peg: int, to_peg: int) -> Tuple["HanoiState", Move]:
        # thuc hien phep chuyen dia va tra ve trang thai moi + doi tuong Move
        if not self.can_move(from_peg, to_peg):
            raise ValueError(
                f"Nuoc di khong hop le: {PEG_NAMES[from_peg]} -> {PEG_NAMES[to_peg]}"
            )

        moving_disk = self.pegs[from_peg][-1]
        new_pegs = [list(peg) for peg in self.pegs]
        new_pegs[from_peg].pop()
        new_pegs[to_peg].append(moving_disk)

        next_state = HanoiState(tuple(tuple(p) for p in new_pegs))
        return next_state, Move(from_peg=from_peg, to_peg=to_peg, disk=moving_disk)

    def get_valid_moves(self) -> List[Tuple[int, int]]:
        # liet ke tat ca cac cap (coc_nguon, coc_dich) hop le tu trang thai hien tai
        moves: List[Tuple[int, int]] = []
        for src in range(3):
            for dst in range(3):
                if self.can_move(src, dst):
                    moves.append((src, dst))
        return moves

    def get_successors(self) -> List[Tuple[Move, "HanoiState"]]:
        # sinh ra danh sach cac trang thai ke tiep co the di toi trong 1 buoc
        successors: List[Tuple[Move, HanoiState]] = []
        for src, dst in self.get_valid_moves():
            next_state, move = self.apply_move(src, dst)
            successors.append((move, next_state))
        return successors

    def format_ascii(self) -> str:
        # in trang thai 3 coc dang text de xem nhanh tren console
        lines = []
        for idx, peg in enumerate(self.pegs):
            disks_str = ", ".join(str(d) for d in peg) if peg else "trong"
            lines.append(f"Coc {PEG_NAMES[idx]}: [{disks_str}]")
        return " | ".join(lines)


def load_knowledge_base(path: str = "data/knowledge_base.json") -> dict:
    # doc file co so tri thuc va bo test case tu thu muc data
    kb_path = Path(path)
    with kb_path.open("r", encoding="utf-8") as f:
        return json.load(f)
