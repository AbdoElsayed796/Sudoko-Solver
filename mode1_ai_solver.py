# mode1_controller_qt.py
"""
Mode 1: AI Solver Mode (PyQt5)
Shows AI agent solving randomly generated Sudoku puzzles
with arc consistency visualization
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QRadioButton, QButtonGroup, QGroupBox, QApplication
)
from PyQt5.QtCore import Qt
import sys
import time

from Sudoku_GUI import SudokuGUI      # your PyQt SudokuGUI
from sudoku_csp import SudokuCSP
from sudoku_generator import SudokuGenerator, SAMPLE_PUZZLES


class Mode1Controller(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Mode 1 — AI Solver")
        self.setStyleSheet(f"background-color: {SudokuGUI.BG_COLOR}; color: {SudokuGUI.TEXT_COLOR};")

        # Core components
        self.gui = SudokuGUI()
        self.csp = SudokuCSP()
        self.generator = SudokuGenerator()

        # Difficulty state
        self._difficulty = "medium"

        # Layout
        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(12, 12, 12, 12)
        self.setLayout(root_layout)

        # Controls: difficulty + generate + samples
        controls_box = QGroupBox("")
        controls_layout = QHBoxLayout()
        controls_box.setLayout(controls_layout)
        controls_box.setStyleSheet(f"color: {SudokuGUI.TEXT_COLOR};")
        root_layout.addWidget(controls_box)

        # Difficulty radio buttons
        self.diff_group = QButtonGroup(self)
        for diff in ("easy", "medium", "hard"):
            rb = QRadioButton(diff.capitalize())
            rb.setStyleSheet(f"color: {SudokuGUI.TEXT_COLOR};")
            if diff == "medium":
                rb.setChecked(True)
            rb.toggled.connect(lambda checked, d=diff: self._on_diff_toggled(d, checked))
            self.diff_group.addButton(rb)
            controls_layout.addWidget(rb)

        # Generate button
        gen_btn = QPushButton("Generate New Puzzle")
        gen_btn.clicked.connect(self.generate_new_puzzle)
        gen_btn.setCursor(Qt.PointingHandCursor)
        controls_layout.addWidget(gen_btn)

        # Sample buttons
        samples_layout = QHBoxLayout()
        for diff in ("easy", "medium", "hard"):
            b = QPushButton(f"Sample {diff.capitalize()}")
            b.clicked.connect(lambda _, d=diff: self.load_sample(d))
            b.setCursor(Qt.PointingHandCursor)
            samples_layout.addWidget(b)
        controls_layout.addLayout(samples_layout)

        # Add Sudoku GUI below controls
        root_layout.addWidget(self.gui)

        # Hook GUI callbacks (SudokuGUI uses set_*_callback style)
        self.gui.set_solve_callback(self.solve_puzzle)
        self.gui.set_validate_callback(self.validate_puzzle)

        # generate initial puzzle
        self.generate_new_puzzle()

    # Difficulty toggled
    def _on_diff_toggled(self, diff, checked):
        if checked:
            self._difficulty = diff

    # Generate new puzzle
    def generate_new_puzzle(self):
        diff = self._difficulty
        self.gui.update_status("Generating puzzle...", SudokuGUI.BUTTON_COLOR)
        self.gui.clear_log()
        QApplication.processEvents()

        puzzle = self.generator.generate_puzzle(diff)
        self.gui.set_grid(puzzle)

        empty_cells = sum(row.count(0) for row in puzzle)
        self.gui.update_info(
            difficulty=diff.capitalize(),
            empty=empty_cells,
            time="--",
            status="Ready to solve"
        )

        self.gui.append_log(f"Generated new {diff} puzzle")
        self.gui.append_log(f"Empty cells: {empty_cells}")

    # Load sample puzzle
    def load_sample(self, difficulty: str):
        puzzle = SAMPLE_PUZZLES[difficulty]
        self.gui.set_grid(puzzle)

        empty_cells = sum(row.count(0) for row in puzzle)
        self.gui.update_info(
            difficulty=difficulty.capitalize() + " (Sample)",
            empty=empty_cells,
            time="--",
            status="Ready to solve"
        )

        self.gui.clear_log()
        self.gui.append_log(f"Loaded sample {difficulty} puzzle")

    # Solve using CSP
    def solve_puzzle(self):
        grid = self.gui.get_grid()

        # Validate first using CSP.validate_puzzle
        is_valid, message = self.csp.validate_puzzle(grid)
        if not is_valid:
            self.gui.show_error("Invalid Puzzle", message)
            self.gui.update_status("Invalid puzzle", SudokuGUI.INVALID_COLOR)
            return

        self.gui.clear_log()
        self.gui.update_status("Solving...", SudokuGUI.BUTTON_COLOR)
        self.gui.append_log("Starting CSP solver with Arc Consistency...")
        QApplication.processEvents()

        # Initialize CSP and domains
        self.csp = SudokuCSP()
        self.csp.initialize_domains(grid)

        start_time = time.time()
        success, solved_grid = self.csp.solve_with_arc_consistency()
        end_time = time.time()
        solve_time = end_time - start_time

        if success:
            # Print AC log
            self.gui.append_log("\n" + "=" * 50)
            self.gui.append_log("ARC CONSISTENCY PROCESS:")
            self.gui.append_log("=" * 50)
            for log_entry in self.csp.get_arc_consistency_tree():
                self.gui.append_log(log_entry)

            self.gui.append_log("\n" + "=" * 50)
            self.gui.append_log(f"Puzzle solved in {solve_time:.4f} seconds")
            self.gui.append_log(f"Backtracking iterations: {self.csp.iterations}")
            self.gui.append_log("=" * 50)

            # Update info & animate
            self.gui.update_info(time=f"{solve_time:.4f}s", status="Solved")
            self.gui.animate_solution(solved_grid, delay=30)

            self.gui.show_success(
                "Success!",
                f"Puzzle solved in {solve_time:.4f} seconds!\nBacktracking iterations: {self.csp.iterations}"
            )
        else:
            self.gui.append_log("Failed to solve puzzle!")
            self.gui.update_status("Failed to solve", SudokuGUI.INVALID_COLOR)
            self.gui.show_error("Solve Failed", "Could not solve this puzzle.")

    # Validate puzzle
    def validate_puzzle(self):
        grid = self.gui.get_grid()
        self.gui.update_status("Validating...", SudokuGUI.BUTTON_COLOR)
        QApplication.processEvents()

        is_valid, message = self.csp.validate_puzzle(grid)
        if is_valid:
            self.gui.update_status("Valid puzzle", SudokuGUI.VALID_COLOR)
            self.gui.show_success("Validation", message)
        else:
            self.gui.update_status("Invalid puzzle", SudokuGUI.INVALID_COLOR)
            self.gui.show_error("Validation", message)


# Entrypoint
def main():
    app = QApplication(sys.argv)
    w = Mode1Controller()
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
