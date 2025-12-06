# mode2_controller_qt.py
"""
Mode 2: User Input Mode (PyQt5)
Interactive mode that checks constraints for each number entered (BONUS)
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QGroupBox, QApplication
)
from PyQt5.QtCore import Qt
import sys
import time

from Sudoku_GUI import SudokuGUI
from sudoku_csp import SudokuCSP
from sudoku_generator import SAMPLE_PUZZLES


class Mode2Controller(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Mode 2 — User Input (Interactive)")
        self.setStyleSheet(f"background-color: {SudokuGUI.BG_COLOR}; color: {SudokuGUI.TEXT_COLOR};")

        self.gui = SudokuGUI()
        self.csp = SudokuCSP()

        # Layout
        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(12, 12, 12, 12)
        self.setLayout(root_layout)

        # Instruction box
        instr_box = QGroupBox("")
        instr_layout = QHBoxLayout()
        instr_box.setLayout(instr_layout)
        instr_box.setStyleSheet(f"color: {SudokuGUI.TEXT_COLOR};")
        instr_label = QLabel(
            "📝 Interactive Mode: Enter your puzzle — Real-time constraint validation enabled."
        )
        instr_label.setStyleSheet(f"color: {SudokuGUI.TEXT_COLOR};")
        instr_layout.addWidget(instr_label)
        root_layout.addWidget(instr_box)

        # Quick load samples
        sample_box = QGroupBox("Quick Load")
        sample_layout = QHBoxLayout()
        sample_box.setLayout(sample_layout)
        sample_box.setStyleSheet(f"color: {SudokuGUI.TEXT_COLOR};")
        for diff in ("easy", "medium", "hard"):
            b = QPushButton(diff.capitalize())
            b.clicked.connect(lambda _, d=diff: self.load_sample(d))
            b.setCursor(Qt.PointingHandCursor)
            sample_layout.addWidget(b)
        root_layout.addWidget(sample_box)

        # Add Sudoku GUI
        root_layout.addWidget(self.gui)

        # Hook callbacks
        self.gui.set_solve_callback(self.solve_puzzle)
        self.gui.set_validate_callback(self.validate_puzzle)
        self.gui.set_check_input_callback(self.check_input)  # BONUS

        # Initialize UI state
        self.gui.clear_grid()
        self.gui.update_status("Ready for input", SudokuGUI.VALID_COLOR)
        self.gui.append_log("Welcome to Interactive Mode!")
        self.gui.append_log("Enter numbers 1-9 in the grid.")
        self.gui.append_log("Invalid entries will flash red (BONUS feature).")
        self.gui.append_log("Click 'Solve Puzzle' when ready.")

    # Real-time check (called by SudokuGUI on change)
    def check_input(self, row: int, col: int, num: int) -> bool:
        grid = self.gui.get_grid()
        original = grid[row][col]
        grid[row][col] = 0

        is_valid = SudokuCSP.is_valid_placement_static(grid, row, col, num)

        if not is_valid:
            self.gui.append_log(f"⚠ Invalid: {num} at ({row+1},{col+1}) violates constraints")
            grid[row][col] = original
        else:
            self.gui.append_log(f"✓ Valid: {num} at ({row+1},{col+1})")

        return is_valid

    # Load a sample puzzle
    def load_sample(self, difficulty: str):
        puzzle = SAMPLE_PUZZLES[difficulty]
        self.gui.set_grid(puzzle)

        empty_cells = sum(row.count(0) for row in puzzle)
        self.gui.update_info(
            difficulty=difficulty.capitalize(),
            empty=empty_cells,
            time="--",
            status="Sample loaded"
        )

        self.gui.clear_log()
        self.gui.append_log(f"Loaded {difficulty} sample puzzle")
        self.gui.append_log("You can modify it or solve as-is")

    # Validate current puzzle
    def validate_puzzle(self):
        grid = self.gui.get_grid()

        if all(cell == 0 for row in grid for cell in row):
            self.gui.show_error("Empty Puzzle", "Please enter some numbers first!")
            return

        self.gui.update_status("Validating...", SudokuGUI.BUTTON_COLOR)
        self.gui.append_log("\nValidating puzzle...")
        QApplication.processEvents()

        is_valid, message = self.csp.validate_puzzle(grid)
        if is_valid:
            self.gui.update_status("Valid and solvable!", SudokuGUI.VALID_COLOR)
            self.gui.append_log("✓ " + message)
            self.gui.show_success("Validation Success", message)
        else:
            self.gui.update_status("Invalid puzzle", SudokuGUI.INVALID_COLOR)
            self.gui.append_log("✗ " + message)
            self.gui.show_error("Validation Failed", message)

    # Solve user's puzzle
    def solve_puzzle(self):
        grid = self.gui.get_grid()

        if all(cell == 0 for row in grid for cell in row):
            self.gui.show_error("Empty Puzzle", "Please enter a puzzle first!")
            return

        is_valid, message = self.csp.validate_puzzle(grid)
        if not is_valid:
            self.gui.show_error("Invalid Puzzle", message)
            self.gui.update_status("Invalid puzzle", SudokuGUI.INVALID_COLOR)
            return

        self.gui.clear_log()
        self.gui.update_status("Solving...", SudokuGUI.BUTTON_COLOR)
        self.gui.append_log("=" * 50)
        self.gui.append_log("SOLVING USER PUZZLE WITH CSP")
        self.gui.append_log("=" * 50)
        self.gui.append_log("Initializing domains...")
        QApplication.processEvents()

        # Initialize and solve
        self.csp = SudokuCSP()
        self.csp.initialize_domains(grid)

        empty_cells = sum(row.count(0) for row in grid)
        self.gui.append_log(f"Empty cells to fill: {empty_cells}")

        start = time.time()
        success, solved_grid = self.csp.solve_with_arc_consistency()
        end = time.time()
        solve_time = end - start

        if success:
            ac_log = self.csp.get_arc_consistency_tree()
            self.gui.append_log("\n" + "=" * 50)
            self.gui.append_log("ARC CONSISTENCY PROCESS:")
            self.gui.append_log("=" * 50)
            for entry in ac_log:
                self.gui.append_log(entry)

            self.gui.append_log("\n" + "=" * 50)
            self.gui.append_log("SOLUTION STATISTICS:")
            self.gui.append_log("=" * 50)
            self.gui.append_log(f"Total solving time: {solve_time:.4f} seconds")
            self.gui.append_log(f"Backtracking iterations: {self.csp.iterations}")
            self.gui.append_log(f"Cells filled: {empty_cells}")
            self.gui.append_log(f"Arc consistency reductions: {len(ac_log)}")
            self.gui.append_log("=" * 50)

            self.gui.update_info(time=f"{solve_time:.4f}s", empty=0)
            self.gui.animate_solution(solved_grid, delay=30)

            self.gui.show_success(
                "Puzzle Solved!",
                f"Successfully solved in {solve_time:.4f} seconds!\n\n"
                f"Statistics:\n"
                f"• Backtracking iterations: {self.csp.iterations}\n"
                f"• Arc consistency steps: {len(ac_log)}\n"
                f"• Cells filled: {empty_cells}"
            )
        else:
            self.gui.append_log("\n" + "=" * 50)
            self.gui.append_log("SOLVING FAILED")
            self.gui.append_log("=" * 50)
            self.gui.append_log("The puzzle could not be solved.")
            self.gui.append_log("This might mean:")
            self.gui.append_log("1. The puzzle has no solution")
            self.gui.append_log("2. Multiple solutions exist")
            self.gui.append_log("3. Contradictory constraints")

            self.gui.update_status("Unsolvable", SudokuGUI.INVALID_COLOR)
            self.gui.show_error("Solving Failed", "Could not solve this puzzle.\nPlease check your input for errors.")


# Entrypoint
def main():
    app = QApplication(sys.argv)
    w = Mode2Controller()
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
