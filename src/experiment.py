# module chay thuc nghiem, danh gia hieu nang va xuat ket qua ra thu muc result
import csv
import json
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")  # dung backend khong can cua so hien thi de xuat file anh
import matplotlib.pyplot as plt

from src.state import load_knowledge_base
from src.search_algorithms import SolveResult, solve_bfs, solve_dfs, solve_astar
from src.recursive_solver import solve_recursive, theoretical_min_steps


def run_comparison_benchmark(n_values: List[int]) -> List[Dict]:
    # chay so sanh 4 phuong phap: De quy, A*, BFS, DFS tren cac gia tri n
    records: List[Dict] = []
    solvers = [
        ("De quy", solve_recursive),
        ("A*", solve_astar),
        ("BFS", solve_bfs),
        ("DFS", solve_dfs),
    ]

    for n in n_values:
        min_steps = theoretical_min_steps(n)
        for algo_name, solver_fn in solvers:
            res: SolveResult = solver_fn(n)
            records.append(
                {
                    "n": n,
                    "algorithm": algo_name,
                    "num_steps": res.num_steps,
                    "theoretical_min_steps": min_steps,
                    "is_optimal": res.is_optimal,
                    "states_explored": res.states_explored,
                    "max_frontier": res.max_frontier,
                    "execution_time_ms": round(res.execution_time_ms, 4),
                }
            )
    return records


def run_min_steps_analysis(n_values: List[int]) -> List[Dict]:
    # phan tich so buoc toi thieu (2^n - 1) va khong gian trang thai (3^n) theo n
    records: List[Dict] = []
    for n in n_values:
        res = solve_recursive(n)
        min_steps = theoretical_min_steps(n)
        total_states = 3 ** n
        records.append(
            {
                "n": n,
                "min_steps_formula": min_steps,
                "recursive_steps": res.num_steps,
                "matches_formula": (res.num_steps == min_steps),
                "total_state_space_3n": total_states,
                "recursive_calls": res.states_explored,
                "execution_time_ms": round(res.execution_time_ms, 4),
            }
        )
    return records


def _save_csv(path: Path, fieldnames: List[str], rows: List[Dict]) -> None:
    # ghi danh sach dict ra file csv voi encoding utf-8-sig de mo tot bang Excel
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _generate_charts(
    comparison_rows: List[Dict],
    min_steps_rows: List[Dict],
    output_dir: Path,
) -> None:
    # ve va luu 3 bieu do danh gia vao thu muc result
    algos = ["De quy", "A*", "BFS", "DFS"]
    colors = {"De quy": "#2ECC71", "A*": "#3498DB", "BFS": "#E67E22", "DFS": "#E74C3C"}
    markers = {"De quy": "o", "A*": "s", "BFS": "^", "DFS": "D"}

    # 1. bieu do so sanh thoi gian chay (ms)
    plt.figure(figsize=(8.5, 5))
    for algo in algos:
        sub = [r for r in comparison_rows if r["algorithm"] == algo]
        xs = [r["n"] for r in sub]
        ys = [r["execution_time_ms"] for r in sub]
        plt.plot(xs, ys, label=algo, color=colors[algo], marker=markers[algo], linewidth=2)
    plt.title("So sanh thoi gian chay cua cac thuat toan theo so dia n")
    plt.xlabel("So dia (n)")
    plt.ylabel("Thoi gian chay (ms)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "chart_execution_time.png", dpi=150)
    plt.close()

    # 2. bieu do so sanh so trang thai / nut duoc duyet
    plt.figure(figsize=(8.5, 5))
    for algo in algos:
        sub = [r for r in comparison_rows if r["algorithm"] == algo]
        xs = [r["n"] for r in sub]
        ys = [r["states_explored"] for r in sub]
        plt.plot(xs, ys, label=algo, color=colors[algo], marker=markers[algo], linewidth=2)
    plt.title("So sanh so trang thai (hoac loi goi de quy) duoc duyet theo n")
    plt.xlabel("So dia (n)")
    plt.ylabel("So trang thai duoc duyet")
    plt.yscale("log")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "chart_states_explored.png", dpi=150)
    plt.close()

    # 3. bieu do tang truong so buoc toi thieu 2^n - 1
    xs_min = [r["n"] for r in min_steps_rows]
    ys_min = [r["min_steps_formula"] for r in min_steps_rows]
    plt.figure(figsize=(8.5, 5))
    plt.plot(xs_min, ys_min, color="#8E44AD", marker="o", linewidth=2, label="T(n) = 2^n - 1")
    plt.title("Phan tich so buoc toi thieu T(n) = 2^n - 1 theo so dia n")
    plt.xlabel("So dia (n)")
    plt.ylabel("So buoc toi thieu")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "chart_min_steps_growth.png", dpi=150)
    plt.close()


def _write_text_summary(
    comparison_rows: List[Dict],
    min_steps_rows: List[Dict],
    output_dir: Path,
) -> None:
    # xuat file bao cao tom tat dang text de doc nhanh trong thu muc result
    lines: List[str] = []
    lines.append("KET QUA THUC NGHIEM VA DANH GIA BAI TOAN THAP HA NOI")
    lines.append("=" * 78)
    lines.append("")
    lines.append("1. SO SANH CAC THUAT TOAN (De quy, A*, BFS, DFS)")
    lines.append("-" * 78)
    header = (
        f"{'n':>3} | {'Thuat toan':<10} | {'So buoc':>8} | {'Toi uu':>7} | "
        f"{'Trang thai':>10} | {'Frontier':>8} | {'Thoi gian (ms)':>14}"
    )
    lines.append(header)
    lines.append("-" * 78)

    for r in comparison_rows:
        opt_str = "Co" if r["is_optimal"] else "Khong"
        lines.append(
            f"{r['n']:>3} | {r['algorithm']:<10} | {r['num_steps']:>8} | {opt_str:>7} | "
            f"{r['states_explored']:>10} | {r['max_frontier']:>8} | {r['execution_time_ms']:>14.4f}"
        )

    lines.append("")
    lines.append("2. PHAN TICH SO BUOC TOI THIEU T(n) = 2^n - 1")
    lines.append("-" * 78)
    lines.append(
        f"{'n':>3} | {'Toi thieu (2^n-1)':>18} | {'Khong gian 3^n':>16} | {'Thoi gian De quy (ms)':>22}"
    )
    lines.append("-" * 78)
    for r in min_steps_rows:
        lines.append(
            f"{r['n']:>3} | {r['min_steps_formula']:>18} | "
            f"{r['total_state_space_3n']:>16} | {r['execution_time_ms']:>22.4f}"
        )

    lines.append("")
    lines.append("3. NHAN XET DANH GIA")
    lines.append("-" * 78)
    lines.append("- De quy: luon cho loi giai toi uu 2^n - 1 buoc, nhanh nhat va ton it bo nho nhat (O(n)).")
    lines.append("- A* (heuristic h(s) = 2^(k-1)): luon tim duoc loi giai toi uu, so trang thai duyet it hon BFS ro ret.")
    lines.append("- BFS: dam bao loi giai toi uu, nhung phai duyet gan nhu toan bo khong gian trang thai 3^n.")
    lines.append("- DFS: khong dam bao toi uu (so buoc thuong lon hon 2^n - 1 rat nhieu), de di vong neu khong co heuristic.")
    lines.append("- So buoc toi thieu tang theo ham mu 2^n - 1, moi lan tang them 1 dia thi so buoc tang gap doi.")

    (output_dir / "danh_gia_thuc_nghiem.txt").write_text("\n".join(lines), encoding="utf-8")


def run_all_experiments(output_dir: str = "result") -> Dict:
    # ham dieu phoi chay toan bo thuc nghiem va luu ket qua ra thu muc result
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    kb = load_knowledge_base()
    comp_n = kb["benchmark_configs"]["search_comparison_n_values"]
    min_n = kb["benchmark_configs"]["min_steps_analysis_n_values"]

    comparison_rows = run_comparison_benchmark(comp_n)
    min_steps_rows = run_min_steps_analysis(min_n)

    _save_csv(
        out_path / "benchmark_comparison.csv",
        [
            "n",
            "algorithm",
            "num_steps",
            "theoretical_min_steps",
            "is_optimal",
            "states_explored",
            "max_frontier",
            "execution_time_ms",
        ],
        comparison_rows,
    )

    _save_csv(
        out_path / "min_steps_analysis.csv",
        [
            "n",
            "min_steps_formula",
            "recursive_steps",
            "matches_formula",
            "total_state_space_3n",
            "recursive_calls",
            "execution_time_ms",
        ],
        min_steps_rows,
    )

    summary_data = {
        "comparison": comparison_rows,
        "min_steps_analysis": min_steps_rows,
    }
    with (out_path / "experiment_results.json").open("w", encoding="utf-8") as f:
        json.dump(summary_data, f, ensure_ascii=False, indent=2)

    _generate_charts(comparison_rows, min_steps_rows, out_path)
    _write_text_summary(comparison_rows, min_steps_rows, out_path)

    return summary_data
