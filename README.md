# BTL-2: He thong giai bai toan Thap Ha Noi

Chuong trinh Python giai bai toan Thap Ha Noi voi so luong dia tuy chon, ap dung cac phuong phap tim kiem trong khong gian trang thai (**BFS**, **DFS**, **A\***), phuong phap **De quy**, giao dien mo phong **Tkinter**, va module thuc nghiem xuat bao cao danh gia.

## Cau truc thu muc

```text
btl-2/
├── main.py                      # Diem vao chinh (GUI / CLI / Benchmark)
├── requirements.txt             # Thu vien can thiet (matplotlib)
├── Bao_cao_Thap_Ha_Noi.docx     # Bao cao Word tom tat bai toan, phuong phap, co so tri thuc va ket qua
├── data/
│   └── knowledge_base.json      # Co so tri thuc (luat, phep toan, heuristic, test case)
├── src/
│   ├── state.py                 # Bieu dien trang thai 3 coc va phep toan hop le
│   ├── search_algorithms.py     # Thuat toan tim kiem BFS, DFS, A*
│   ├── recursive_solver.py      # Phuong phap giai de quy va ham kiem chung / so sanh
│   ├── gui.py                   # Giao dien mo phong di chuyen dia bang Tkinter
│   └── experiment.py            # Chay thuc nghiem va xuat ket qua ra thu muc result/
├── tests/
│   └── test_hanoi.py            # Bo unit test kiem tra tinh dung dan cac thuat toan
└── result/                      # Ket qua thuc nghiem (CSV, JSON, TXT va 3 bieu do PNG)
```

## Huong dan chay

1. Cai dat thu vien ve bieu do (neu chua co):
   ```powershell
   pip install -r requirements.txt
   ```
2. Mo giao dien mo phong Tkinter:
   ```powershell
   python main.py --gui
   ```
3. Chay che do dong lenh (CLI):
   ```powershell
   python main.py --cli -n 4 --algo all --show-moves
   ```
4. Chay thuc nghiem va xuat ket qua vao thu muc `result/`:
   ```powershell
   python main.py --benchmark
   ```
5. Chay unit test:
   ```powershell
   python -m unittest discover -s tests -v
   ```
