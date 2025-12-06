from PyQt5.QtWidgets import (
    QWidget, QLineEdit, QGridLayout, QVBoxLayout, QLabel, QPushButton,
    QHBoxLayout, QMessageBox, QGroupBox, QTextEdit, QApplication, QFrame
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
from typing import List, Callable, Optional


class SudokuGUI(QWidget):
    BG_COLOR = "#1a1a2e"
    GRID_COLOR = "#16213e"
    CELL_COLOR = "#0f3460"
    FIXED_CELL_COLOR = "#533483"
    SELECTED_COLOR = "#e94560"
    TEXT_COLOR = "#eaeaea"
    BUTTON_COLOR = "#e94560"
    BUTTON_HOVER = "#c23854"
    VALID_COLOR = "#06d6a0"
    INVALID_COLOR = "#ef476f"

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sudoku CSP Solver - Alexandria University")
        self.setStyleSheet(f"background-color: {self.BG_COLOR}; color: {self.TEXT_COLOR};")

        self.cells: List[List[QLineEdit]] = []
        self.original_values = [[0]*9 for _ in range(9)]
        self.selected_cell = None

        self.solve_callback: Optional[Callable] = None
        self.validate_callback: Optional[Callable] = None
        self.check_input_callback: Optional[Callable] = None

        self.animation_delay = 50

        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)

        # LEFT - Grid + Buttons
        left_box = QVBoxLayout()
        layout.addLayout(left_box)

        # Title
        title = QLabel("Sudoku CSP Solver")
        title.setFont(QFont("Arial", 26, QFont.Bold))
        title.setStyleSheet(f"color: {self.TEXT_COLOR};")
        title.setAlignment(Qt.AlignCenter)
        left_box.addWidget(title)

        subtitle = QLabel("Arc Consistency + Backtracking Algorithm")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setStyleSheet(f"color: {self.BUTTON_COLOR};")
        subtitle.setAlignment(Qt.AlignCenter)
        left_box.addWidget(subtitle)

        # Grid
        grid_frame = QFrame()
        grid_frame.setStyleSheet(f"background-color: {self.GRID_COLOR}; padding: 8px;")
        grid_layout = QGridLayout()
        grid_frame.setLayout(grid_layout)
        left_box.addWidget(grid_frame)

        self._create_grid(grid_layout)

        # Buttons
        self._create_buttons(left_box)

        # RIGHT - Info + Logs
        right_box = QVBoxLayout()
        layout.addLayout(right_box)

        self._create_info_panel(right_box)
        self._create_log_panel(right_box)

    def _create_grid(self, layout):
        for i in range(9):
            row_list = []
            for j in range(9):
                cell = QLineEdit()
                cell.setAlignment(Qt.AlignCenter)
                cell.setFont(QFont("Arial", 18, QFont.Bold))
                cell.setMaxLength(1)
                cell.setStyleSheet(f"""
                    background-color: {self.CELL_COLOR};
                    color: {self.TEXT_COLOR};
                    border: 2px solid {self.GRID_COLOR};
                """)

                def make_on_change(r, c):
                    return lambda: self._on_key_release(r, c)

                cell.textChanged.connect(make_on_change(i, j))
                layout.addWidget(cell, i, j)
                row_list.append(cell)

            self.cells.append(row_list)

    def _create_buttons(self, parent_layout):
        btn_row = QHBoxLayout()

        def make_button(text, func):
            btn = QPushButton(text)
            btn.setFixedSize(150, 50)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {self.BUTTON_COLOR};
                    color: {self.TEXT_COLOR};
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color: {self.BUTTON_HOVER};
                }}
            """)
            btn.clicked.connect(func)
            return btn

        self.solve_btn = make_button("Solve Puzzle", self._on_solve_click)
        btn_row.addWidget(self.solve_btn)

        btn_row2 = QHBoxLayout()
        btn_row2.addWidget(make_button("Validate Puzzle", self._on_validate_click))
        btn_row2.addWidget(make_button("Reset Original", self.reset_to_original))

        parent_layout.addLayout(btn_row)
        parent_layout.addLayout(btn_row2)

        clear_btn = make_button("Clear Grid", self.clear_grid)
        parent_layout.addWidget(clear_btn)

    def _create_info_panel(self, parent_layout):
        group = QGroupBox("Puzzle Information")
        group.setStyleSheet(f"color: {self.TEXT_COLOR};")
        layout = QGridLayout()
        group.setLayout(layout)
        parent_layout.addWidget(group)

        self.info_labels = {}

        labels = [
            ("Difficulty:", "difficulty"),
            ("Empty Cells:", "empty"),
            ("Solving Time:", "time"),
            ("Status:", "status")
        ]

        for i, (name, key) in enumerate(labels):
            lbl = QLabel(name)
            val = QLabel("--")
            val.setStyleSheet(f"color: {self.BUTTON_COLOR};")

            layout.addWidget(lbl, i, 0)
            layout.addWidget(val, i, 1)

            self.info_labels[key] = val

    def _create_log_panel(self, parent_layout):
        group = QGroupBox("Arc Consistency Log")
        group.setStyleSheet(f"color: {self.TEXT_COLOR};")
        layout = QVBoxLayout()
        group.setLayout(layout)
        parent_layout.addWidget(group)

        self.log_text = QTextEdit()
        self.log_text.setStyleSheet(f"""
            background-color: {self.CELL_COLOR};
            color: {self.TEXT_COLOR};
        """)
        self.log_text.setReadOnly(True)
        layout.addWidget(self.log_text)

    # --------------- Event Handlers (same names as Tkinter version) ---------------
    def _on_key_release(self, row, col):
        value = self.cells[row][col].text()

        if value and (not value.isdigit() or not (1 <= int(value) <= 9)):
            self.cells[row][col].setText("")
            return

        if value and self.check_input_callback:
            valid = self.check_input_callback(row, col, int(value))
            if not valid:
                self.cells[row][col].setStyleSheet(f"background-color: {self.INVALID_COLOR};")
                QTimer.singleShot(300, lambda: self.cells[row][col].setStyleSheet(f"background-color: {self.CELL_COLOR};"))

    def _on_solve_click(self):
        if self.solve_callback:
            self.solve_callback()

    def _on_validate_click(self):
        if self.validate_callback:
            self.validate_callback()

    # ---------------- Grid Operations ----------------
    def set_grid(self, grid: List[List[int]]):
        self.original_values = [row[:] for row in grid]

        for i in range(9):
            for j in range(9):
                value = grid[i][j]
                cell = self.cells[i][j]
                cell.setText("" if value == 0 else str(value))

                if value != 0:
                    cell.setReadOnly(True)
                    cell.setStyleSheet(f"background-color: {self.FIXED_CELL_COLOR}; color: {self.TEXT_COLOR};")
                else:
                    cell.setReadOnly(False)
                    cell.setStyleSheet(f"background-color: {self.CELL_COLOR}; color: {self.TEXT_COLOR};")

        self._update_info()

    def get_grid(self):
        grid = []
        for i in range(9):
            row = []
            for j in range(9):
                txt = self.cells[i][j].text()
                row.append(int(txt) if txt else 0)
            grid.append(row)
        return grid

    def clear_grid(self):
        for row in self.cells:
            for cell in row:
                cell.setText("")
                cell.setReadOnly(False)
                cell.setStyleSheet(f"background-color: {self.CELL_COLOR}; color: {self.TEXT_COLOR};")

        self.original_values = [[0]*9 for _ in range(9)]
        self._update_info()

    def reset_to_original(self):
        self.set_grid(self.original_values)

    # ---------------- Animation ----------------
    def animate_solution(self, grid: List[List[int]], delay=50):
        current = self.get_grid()
        changes = []

        for i in range(9):
            for j in range(9):
                if current[i][j] == 0 and grid[i][j] != 0:
                    changes.append((i, j, grid[i][j]))

        self._animate_step(changes, 0, delay)

    def _animate_step(self, changes, idx, delay):
        if idx >= len(changes):
            self.update_status("Solved!", self.VALID_COLOR)
            return

        r, c, v = changes[idx]
        cell = self.cells[r][c]

        cell.setText(str(v))
        cell.setStyleSheet(f"background-color: {self.VALID_COLOR};")

        QTimer.singleShot(delay, lambda:
            cell.setStyleSheet(f"background-color: {self.CELL_COLOR};")
        )

        QTimer.singleShot(delay, lambda:
            self._animate_step(changes, idx + 1, delay)
        )

    # ---------------- Info + Logs ----------------
    def update_info(self, **kwargs):
        for key, value in kwargs.items():
            if key in self.info_labels:
                self.info_labels[key].setText(str(value))

    def _update_info(self):
        grid = self.get_grid()
        empty = sum(row.count(0) for row in grid)
        self.update_info(empty=empty)

    def update_status(self, text, color=None):
        self.info_labels["status"].setText(text)
        if color:
            self.info_labels["status"].setStyleSheet(f"color: {color};")

    def append_log(self, message):
        self.log_text.append(message)

    def clear_log(self):
        self.log_text.clear()

    # ---------------- Callbacks ----------------
    def set_solve_callback(self, cb): self.solve_callback = cb
    def set_validate_callback(self, cb): self.validate_callback = cb
    def set_check_input_callback(self, cb): self.check_input_callback = cb

    # ---------------- Dialogs ----------------
    def show_error(self, title, msg): QMessageBox.critical(self, title, msg)
    def show_info(self, title, msg): QMessageBox.information(self, title, msg)
    def show_success(self, title, msg): QMessageBox.information(self, title, msg)
