# module giao dien mo phong bai toan thap ha noi bang Tkinter
import tkinter as tk
from tkinter import messagebox, ttk
from typing import List, Optional

from src.state import HanoiState, Move, PEG_NAMES
from src.search_algorithms import SolveResult, solve_bfs, solve_dfs, solve_astar
from src.recursive_solver import solve_recursive, theoretical_min_steps


# bang mau sac cho tung dia de de phan biet khi mo phong
DISK_COLORS = [
    "#E74C3C",  # do
    "#E67E22",  # cam
    "#F1C40F",  # vang
    "#2ECC71",  # xanh la
    "#1ABC9C",  # ngoc
    "#3498DB",  # xanh duong
    "#9B59B6",  # tim
    "#E84393",  # hong
    "#00CEC9",  # cyan
    "#6C5CE7",  # chàm
]


class HanoiGUI:
    # lop giao dien chinh quan ly canvas ve 3 coc va dieu khien mo phong
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Mo phong giai bai toan Thap Ha Noi")
        self.root.geometry("920x640")
        self.root.resizable(False, False)

        # cac bien trang thai mo phong
        self.num_disks_var = tk.IntVar(value=4)
        self.algorithm_var = tk.StringVar(value="A*")
        self.speed_var = tk.IntVar(value=350)  # ms moi buoc

        self.result: Optional[SolveResult] = None
        self.states_history: List[HanoiState] = []
        self.current_step: int = 0
        self.is_playing: bool = False
        self.after_id: Optional[str] = None

        self._build_ui()
        self._reset_board()

    def _build_ui(self) -> None:
        # khung dieu khien tren cung
        control_frame = ttk.LabelFrame(self.root, text="Cau hinh va dieu khien", padding=10)
        control_frame.pack(fill=tk.X, padx=12, pady=8)

        ttk.Label(control_frame, text="So dia (n):").grid(row=0, column=0, padx=5, sticky=tk.W)
        disk_spin = ttk.Spinbox(
            control_frame, from_=1, to=10, width=5, textvariable=self.num_disks_var,
            command=self._reset_board
        )
        disk_spin.grid(row=0, column=1, padx=5)

        ttk.Label(control_frame, text="Thuat toan:").grid(row=0, column=2, padx=10, sticky=tk.W)
        algo_combo = ttk.Combobox(
            control_frame,
            textvariable=self.algorithm_var,
            values=["De quy", "A*", "BFS", "DFS"],
            state="readonly",
            width=12,
        )
        algo_combo.grid(row=0, column=3, padx=5)

        ttk.Label(control_frame, text="Toc do (ms):").grid(row=0, column=4, padx=10, sticky=tk.W)
        speed_scale = ttk.Scale(
            control_frame, from_=50, to=1000, variable=self.speed_var, orient=tk.HORIZONTAL, length=120
        )
        speed_scale.grid(row=0, column=5, padx=5)

        # cac nut thao tac
        btn_frame = ttk.Frame(control_frame)
        btn_frame.grid(row=0, column=6, padx=10)

        ttk.Button(btn_frame, text="Giai", command=self._solve).pack(side=tk.LEFT, padx=3)
        self.play_btn = ttk.Button(btn_frame, text="Chay", command=self._toggle_play)
        self.play_btn.pack(side=tk.LEFT, padx=3)
        ttk.Button(btn_frame, text="< Lui", command=self._prev_step).pack(side=tk.LEFT, padx=3)
        ttk.Button(btn_frame, text="Tien >", command=self._next_step).pack(side=tk.LEFT, padx=3)
        ttk.Button(btn_frame, text="Dat lai", command=self._reset_board).pack(side=tk.LEFT, padx=3)

        # khung thong ke ket qua
        stats_frame = ttk.Frame(self.root, padding=(12, 2))
        stats_frame.pack(fill=tk.X)

        self.stats_label = ttk.Label(
            stats_frame,
            text="Chua chay thuat toan. Nhan 'Giai' de bat dau.",
            font=("Segoe UI", 10, "bold"),
        )
        self.stats_label.pack(anchor=tk.W)

        # khu vuc chinh: ben trai la canvas mo phong, ben phai la lich su buoc di
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(
            main_frame, width=640, height=450, bg="#F8FAFC",
            highlightthickness=1, highlightbackground="#CBD5E1"
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        log_frame = ttk.LabelFrame(main_frame, text="Chuoi buoc di chuyen", padding=6)
        log_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))

        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL)
        self.move_listbox = tk.Listbox(
            log_frame, width=28, height=24, yscrollcommand=scrollbar.set, font=("Consolas", 9)
        )
        scrollbar.config(command=self.move_listbox.yview)
        self.move_listbox.pack(side=tk.LEFT, fill=tk.Y)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _cancel_timer(self) -> None:
        # huy hen gio animation neu dang chay
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.is_playing = False
        self.play_btn.config(text="Chay")

    def _reset_board(self) -> None:
        # dua ban co ve trang thai ban dau voi so dia dang chon
        self._cancel_timer()
        n = max(1, min(10, self.num_disks_var.get()))
        self.num_disks_var.set(n)

        initial = HanoiState.create_initial(n)
        self.states_history = [initial]
        self.result = None
        self.current_step = 0
        self.move_listbox.delete(0, tk.END)
        self.stats_label.config(
            text=f"So dia: {n} | So buoc toi thieu ly thuyet (2^n - 1): {theoretical_min_steps(n)}"
        )
        self._draw_state(initial)

    def _solve(self) -> None:
        # goi thuat toan da chon va luu lai toan bo lich su trang thai
        self._cancel_timer()
        n = self.num_disks_var.get()
        algo = self.algorithm_var.get()

        # canh bao neu chon so dia qua lon voi tim kiem trang thai
        if algo in ("BFS", "DFS", "A*") and n > 8:
            messagebox.showwarning(
                "Canh bao",
                f"Voi n={n}, thuat toan {algo} co the ton nhieu bo nho va thoi gian.\n"
                "Hay thu n <= 8 cho tim kiem trang thai hoac chon 'De quy'.",
            )
            return

        if algo == "De quy":
            res = solve_recursive(n)
        elif algo == "BFS":
            res = solve_bfs(n)
        elif algo == "DFS":
            res = solve_dfs(n)
        else:
            res = solve_astar(n)

        self.result = res
        # dung danh sach trang thai tuong ung tung buoc di de phuc vu nut Tien/Lui
        state = HanoiState.create_initial(n)
        self.states_history = [state]
        self.move_listbox.delete(0, tk.END)
        self.move_listbox.insert(tk.END, "0. Trang thai ban dau")

        for idx, move in enumerate(res.moves, start=1):
            state, _ = state.apply_move(move.from_peg, move.to_peg)
            self.states_history.append(state)
            self.move_listbox.insert(tk.END, f"{idx}. {move}")

        self.current_step = 0
        self._update_view()

    def _update_view(self) -> None:
        # cap nhat canvas, thanh thong ke va vi tri chon trong listbox
        state = self.states_history[self.current_step]
        highlight_disk = None
        if self.result and self.current_step > 0:
            highlight_disk = self.result.moves[self.current_step - 1].disk

        self._draw_state(state, highlight_disk=highlight_disk)

        if self.result:
            opt_steps = theoretical_min_steps(self.result.num_disks)
            self.stats_label.config(
                text=(
                    f"Thuat toan: {self.result.algorithm} | "
                    f"Buoc: {self.current_step}/{self.result.num_steps} (Toi thieu: {opt_steps}) | "
                    f"Trang thai duyet: {self.result.states_explored} | "
                    f"Thoi gian: {self.result.execution_time_ms:.3f} ms"
                )
            )
            self.move_listbox.selection_clear(0, tk.END)
            self.move_listbox.selection_set(self.current_step)
            self.move_listbox.see(self.current_step)

    def _toggle_play(self) -> None:
        # bat/tat che do tu dong chay mo phong
        if self.result is None:
            self._solve()
            if self.result is None:
                return

        if self.is_playing:
            self._cancel_timer()
        else:
            if self.current_step >= len(self.states_history) - 1:
                self.current_step = 0
            self.is_playing = True
            self.play_btn.config(text="Tam dung")
            self._animate_next()

    def _animate_next(self) -> None:
        # ham goi lap de di chuyen sang buoc tiep theo theo toc do da chon
        if not self.is_playing:
            return
        if self.current_step < len(self.states_history) - 1:
            self.current_step += 1
            self._update_view()
            delay = int(self.speed_var.get())
            self.after_id = self.root.after(delay, self._animate_next)
        else:
            self._cancel_timer()

    def _next_step(self) -> None:
        # di chuyen thu cong toi buoc ke tiep
        self._cancel_timer()
        if self.current_step < len(self.states_history) - 1:
            self.current_step += 1
            self._update_view()

    def _prev_step(self) -> None:
        # quay lai buoc truoc do
        self._cancel_timer()
        if self.current_step > 0:
            self.current_step -= 1
            self._update_view()

    def _draw_state(self, state: HanoiState, highlight_disk: Optional[int] = None) -> None:
        # ve de, 3 coc va toan bo cac dia len canvas
        self.canvas.delete("all")
        width = 640
        base_y = 385
        peg_top_y = 110
        peg_x_positions = [120, 320, 520]

        # ve thanh de ngang
        self.canvas.create_rectangle(40, base_y, width - 40, base_y + 18, fill="#475569", outline="")

        # ve 3 coc va nhan ten coc
        peg_labels = ["Coc A (Nguon)", "Coc B (Trung gian)", "Coc C (Dich)"]
        for idx, px in enumerate(peg_x_positions):
            self.canvas.create_rectangle(px - 6, peg_top_y, px + 6, base_y, fill="#64748B", outline="")
            self.canvas.create_text(
                px, base_y + 34, text=peg_labels[idx], font=("Segoe UI", 10, "bold"), fill="#1E293B"
            )

        # ve cac dia tren tung coc
        n = max(1, state.num_disks)
        max_disk_width = 165
        min_disk_width = 36
        disk_height = min(24, int(240 / max(n, 1)))

        for peg_idx, peg in enumerate(state.pegs):
            px = peg_x_positions[peg_idx]
            for level, disk in enumerate(peg):
                # tinh chieu rong ti le theo kich thuoc dia
                if n == 1:
                    disk_w = max_disk_width * 0.65
                else:
                    ratio = (disk - 1) / (n - 1)
                    disk_w = min_disk_width + ratio * (max_disk_width - min_disk_width)

                x1 = px - disk_w / 2
                x2 = px + disk_w / 2
                y2 = base_y - level * (disk_height + 2)
                y1 = y2 - disk_height

                color = DISK_COLORS[(disk - 1) % len(DISK_COLORS)]
                outline_color = "#0F172A" if disk == highlight_disk else "#334155"
                outline_w = 3 if disk == highlight_disk else 1

                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color, outline=outline_color, width=outline_w
                )
                self.canvas.create_text(
                    px, (y1 + y2) / 2, text=str(disk), font=("Segoe UI", 9, "bold"), fill="#FFFFFF"
                )


def run_gui() -> None:
    # ham khoi chay cua so mo phong Tkinter
    root = tk.Tk()
    HanoiGUI(root)
    root.mainloop()
