# diem vao chinh cua chuong trinh giai bai toan thap ha noi
import argparse

from src.search_algorithms import solve_bfs, solve_dfs, solve_astar
from src.recursive_solver import solve_recursive, compare_methods, theoretical_min_steps
from src.experiment import run_all_experiments


def run_cli(num_disks: int, algo: str, show_moves: bool) -> None:
    # chay che do dong lenh de giai nhanh va in thong ke
    print(f"=== GIAI BAI TOAN THAP HA NOI (n = {num_disks}) ===")
    print(f"So buoc toi thieu ly thuyet (2^n - 1): {theoretical_min_steps(num_disks)}\n")

    if algo == "all":
        results = compare_methods(num_disks)
    elif algo == "recursive":
        results = [solve_recursive(num_disks)]
    elif algo == "bfs":
        results = [solve_bfs(num_disks)]
    elif algo == "dfs":
        results = [solve_dfs(num_disks)]
    elif algo == "astar":
        results = [solve_astar(num_disks)]
    else:
        raise ValueError(f"Thuat toan khong ho tro: {algo}")

    for res in results:
        opt = "Co" if res.is_optimal else "Khong"
        print(
            f"[{res.algorithm:<6}] So buoc: {res.num_steps:<5} | Toi uu: {opt:<5} | "
            f"Trang thai duyet: {res.states_explored:<6} | Thoi gian: {res.execution_time_ms:.4f} ms"
        )
        if show_moves:
            for idx, move in enumerate(res.moves, start=1):
                print(f"   Buoc {idx:>3}: {move}")
            print()


def main() -> None:
    # phan tich tham so dong lenh de chon che do GUI, CLI hoac Benchmark
    parser = argparse.ArgumentParser(description="He thong giai bai toan Thap Ha Noi")
    parser.add_argument("--gui", action="store_true", help="Mo giao dien mo phong Tkinter")
    parser.add_argument("--cli", action="store_true", help="Chay che do dong lenh")
    parser.add_argument("--benchmark", action="store_true", help="Chay thuc nghiem va xuat thu muc result")
    parser.add_argument("-n", "--disks", type=int, default=4, help="So luong dia (mac dinh: 4)")
    parser.add_argument(
        "--algo",
        choices=["all", "recursive", "astar", "bfs", "dfs"],
        default="all",
        help="Thuat toan su dung trong che do CLI",
    )
    parser.add_argument("--show-moves", action="store_true", help="In chi tiet tung buoc di chuyen")

    args = parser.parse_args()

    if args.benchmark:
        print("Dang chay thuc nghiem va xuat ket qua ra thu muc 'result'...")
        run_all_experiments("result")
        print("Hoan tat! Kiem tra thu muc 'result/' de xem bang so lieu va bieu do.")
    elif args.cli:
        run_cli(args.disks, args.algo, args.show_moves)
    else:
        # mac dinh mo giao dien mo phong Tkinter
        from src.gui import run_gui
        run_gui()


if __name__ == "__main__":
    main()
