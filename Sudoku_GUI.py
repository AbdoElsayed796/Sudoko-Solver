"""
Sudoku CSP Solver - PyQt5 GUI Implementation (Dark Mode, Fixed Layout)
"""

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QGridLayout, QLabel, QPushButton, QLineEdit,
                             QComboBox, QTextEdit, QGroupBox, QMessageBox,
                             QFrame, QSplitter, QTabWidget)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QIntValidator
import time
from datetime import datetime

# Attempt to import user's logic (preferred). If not present, use safe stubs so UI runs.

from sudoko_logic import SudokuSolver, generate_random_puzzle, validate_board

class SudokuCell(QLineEdit):
    """Custom Sudoku cell with better styling (1 char, centered)."""
    def __init__(self):
        super().__init__()
        self.setMaxLength(1)
        self.setAlignment(Qt.AlignCenter)
        self.setFixedSize(45, 45)
        f = QFont('Segoe UI', 14)
        f.setBold(True)
        self.setFont(f)
        # Accept only digits 1-9
        self.setValidator(QIntValidator(1, 9))


class SudokuGUI(QMainWindow):
    def __init__(self):
        super().__init__()

        # Dark theme color palette
        self.colors = {
            'bg': '#0f1724',            # window background
            'secondary_bg': '#0b1220',  # panels
            'accent': '#1f2937',        # subtle lines
            'highlight': '#7c3aed',     # purple accent
            'text': '#e6eef8',          # main text
            'success': '#10b981',       # green
            'pre_filled': '#ff6b6b',    # prefilled cells (reddish)
            'user_input': '#1e90ff',    # user input blue
            'grid_line': '#263343',
            'invalid': '#ff4757',
            'grid_border': '#475569',
            'cell_bg': '#071127',
            'box_separator': '#0b1220'
        }

        # Game state
        self.board = [[0] * 9 for _ in range(9)]
        self.original_board = [[0] * 9 for _ in range(9)]
        self.cells = {}
        self.solver = None
        self.solving = False

        # Statistics
        self.solve_time = 0.0
        self.arc_steps = 0
        self.backtrack_steps = 0

        self.init_ui()

    def init_ui(self):
        """Initialize UI with dark theme and layouts."""
        self.setWindowTitle("Sudoku CSP Solver - Alexandria University")
        self.setGeometry(50, 50, 1350, 820)

        # Global stylesheet (dark)
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {self.colors['bg']};
            }}
            QWidget {{
                background-color: {self.colors['bg']};
                color: {self.colors['text']};
                font-family: 'Segoe UI', Arial, sans-serif;
            }}
            QLabel {{
                color: {self.colors['text']};
            }}
            QPushButton {{
                background-color: {self.colors['highlight']};
                color: white;
                border: none;
                padding: 8px 12px;
                font-size: 9pt;
                font-weight: 600;
                border-radius: 6px;
                min-height: 30px;
            }}
            QPushButton:hover {{
                background-color: #6d28d9;
            }}
            QPushButton:pressed {{
                background-color: #4c1d95;
            }}
            QLineEdit {{
                background-color: {self.colors['cell_bg']};
                color: {self.colors['text']};
                border: 1px solid {self.colors['accent']};
                font-size: 14pt;
                border-radius: 3px;
            }}
            QLineEdit:focus {{
                border: 2px solid {self.colors['highlight']};
                background-color: #07122b;
            }}
            QComboBox {{
                background-color: {self.colors['secondary_bg']};
                color: {self.colors['text']};
                border: 1px solid {self.colors['accent']};
                padding: 5px;
                font-size: 9pt;
                border-radius: 4px;
                min-height: 26px;
            }}
            QTextEdit {{
                background-color: #071127;
                color: {self.colors['text']};
                border: 1px solid {self.colors['accent']};
                padding: 6px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 8pt;
                border-radius: 5px;
            }}
            QGroupBox {{
                border: 1px solid {self.colors['accent']};
                border-radius: 6px;
                margin-top: 8px;
                padding-top: 8px;
                background-color: {self.colors['secondary_bg']};
                font-size: 9pt;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 3px 6px;
                color: {self.colors['highlight']};
                background-color: transparent;
            }}
            QTabWidget::pane {{
                border: 1px solid {self.colors['accent']};
                border-radius: 6px;
                background-color: {self.colors['secondary_bg']};
            }}
            QTabBar::tab {{
                background-color: {self.colors['accent']};
                color: {self.colors['text']};
                padding: 6px 12px;
                margin-right: 3px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                font-size: 9pt;
            }}
            QTabBar::tab:selected {{
                background-color: {self.colors['highlight']};
                color: white;
            }}
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(12, 10, 12, 10)
        main_layout.setSpacing(8)

        # Compact header
        title_label = QLabel("🧩 SUDOKU CSP SOLVER")
        title_label.setFont(QFont('Segoe UI', 20, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet(f"color: {self.colors['highlight']}; padding: 3px;")
        main_layout.addWidget(title_label)

        splitter = QSplitter(Qt.Horizontal)

        # Left panel with board
        left_panel = QWidget()
        left_panel.setStyleSheet(f"background-color: transparent;")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(4, 4, 4, 4)
        left_layout.setSpacing(6)
        self.create_sudoku_grid(left_layout)
        splitter.addWidget(left_panel)

        # Right panel with controls
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(4, 4, 4, 4)
        right_layout.setSpacing(6)

        self.tabs = QTabWidget()

        control_tab = QWidget()
        control_layout = QVBoxLayout(control_tab)
        control_layout.setContentsMargins(6, 6, 6, 6)
        control_layout.setSpacing(6)
        self.create_control_panel(control_layout)
        self.tabs.addTab(control_tab, "⚙️ Controls")

        arc_tab = QWidget()
        arc_layout = QVBoxLayout(arc_tab)
        arc_layout.setContentsMargins(6, 6, 6, 6)
        arc_layout.setSpacing(6)
        self.create_arc_consistency_panel(arc_layout)
        self.tabs.addTab(arc_tab, "🔗 Arc Consistency")

        right_layout.addWidget(self.tabs)
        splitter.addWidget(right_panel)
        splitter.setSizes([650, 700])

        main_layout.addWidget(splitter)
        self.show()

    def create_sudoku_grid(self, parent_layout):
        """Create the 9x9 grid composed of 3x3 boxes."""
        grid_label = QLabel("📊 SUDOKU BOARD")
        grid_label.setFont(QFont('Segoe UI', 11, QFont.Bold))
        grid_label.setAlignment(Qt.AlignCenter)
        grid_label.setStyleSheet(f"color: {self.colors['highlight']}; padding: 3px;")
        parent_layout.addWidget(grid_label)

        grid_container = QFrame()
        grid_container.setFrameStyle(QFrame.Box | QFrame.Raised)
        grid_container.setLineWidth(2)
        grid_container.setStyleSheet(f"""
            QFrame {{
                background-color: {self.colors['box_separator']};
                border: 2px solid {self.colors['grid_border']};
                border-radius: 6px;
                padding: 6px;
            }}
        """)

        main_grid = QGridLayout(grid_container)
        main_grid.setSpacing(4)
        main_grid.setContentsMargins(4, 4, 4, 4)

        for box_row in range(3):
            for box_col in range(3):
                box = QFrame()
                box.setFrameStyle(QFrame.Panel | QFrame.Raised)
                box.setLineWidth(1)
                box.setStyleSheet(f"""
                    QFrame {{
                        background-color: {self.colors['secondary_bg']};
                        border: 1px solid {self.colors['grid_line']};
                        border-radius: 4px;
                    }}
                """)
                box_layout = QGridLayout(box)
                box_layout.setSpacing(3)
                box_layout.setContentsMargins(4, 4, 4, 4)
                for i in range(3):
                    for j in range(3):
                        actual_row = box_row * 3 + i
                        actual_col = box_col * 3 + j
                        cell = SudokuCell()

                        # Connect validation; capture coordinates with defaults
                        def make_on_change(r, c):
                            return lambda text: self.validate_input(r, c)
                        cell.textChanged.connect(make_on_change(actual_row, actual_col))

                        # Save reference
                        box_layout.addWidget(cell, i, j)
                        self.cells[(actual_row, actual_col)] = cell

                main_grid.addWidget(box, box_row, box_col)

        parent_layout.addWidget(grid_container, alignment=Qt.AlignTop | Qt.AlignHCenter)
        parent_layout.addStretch()

    def create_control_panel(self, parent_layout):
        """Create controls tab contents."""
        mode_group = QGroupBox("🎮 Game Mode")
        mode_layout = QVBoxLayout()
        mode_layout.setSpacing(6)

        difficulty_layout = QHBoxLayout()
        difficulty_label = QLabel("Difficulty:")
        difficulty_label.setFont(QFont('Segoe UI', 9, QFont.Bold))
        difficulty_layout.addWidget(difficulty_label)

        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItems(["easy", "medium", "hard"])
        self.difficulty_combo.setCurrentText("medium")
        difficulty_layout.addWidget(self.difficulty_combo, 1)
        mode_layout.addLayout(difficulty_layout)

        btn_generate = QPushButton("🎲 Generate New Puzzle")
        btn_generate.clicked.connect(self.generate_puzzle)
        mode_layout.addWidget(btn_generate)

        mode_group.setLayout(mode_layout)
        parent_layout.addWidget(mode_group)

        solve_group = QGroupBox("🤖 Solving Algorithm")
        solve_layout = QVBoxLayout()
        solve_layout.setSpacing(6)
        
        btn_hybrid = QPushButton("Solve Current Puzzle")
        btn_hybrid.clicked.connect(self.solve_hybrid)
        solve_layout.addWidget(btn_hybrid)

        solve_group.setLayout(solve_layout)
        parent_layout.addWidget(solve_group)

        utility_group = QGroupBox("🛠️ Utilities")
        utility_layout = QVBoxLayout()
        utility_layout.setSpacing(6)

        btn_clear = QPushButton("🗑️ Clear Board")
        btn_clear.clicked.connect(self.clear_board)
        utility_layout.addWidget(btn_clear)

        btn_validate = QPushButton("✅ Validate Current Input")
        btn_validate.clicked.connect(self.validate_board_action)
        utility_layout.addWidget(btn_validate)

        utility_group.setLayout(utility_layout)
        parent_layout.addWidget(utility_group)

        stats_group = QGroupBox("📊 Statistics")
        stats_layout = QVBoxLayout()
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setMaximumHeight(130)
        self.stats_text.setFont(QFont('Consolas', 9))
        stats_layout.addWidget(self.stats_text)
        stats_group.setLayout(stats_layout)
        parent_layout.addWidget(stats_group)

        log_group = QGroupBox("📝 Activity Log")
        log_layout = QVBoxLayout()
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont('Consolas', 8))
        self.log_text.setMaximumHeight(150)
        log_layout.addWidget(self.log_text)
        log_group.setLayout(log_layout)
        parent_layout.addWidget(log_group)

        parent_layout.addStretch()
        self.log("✨ Welcome to Sudoku CSP Solver!")
        self.log("📌 Generate a puzzle or input your own board to begin.")
        self.update_stats()

    def create_arc_consistency_panel(self, parent_layout):
        """Arc Consistency visualization panel."""
        info_label = QLabel("🔗 Arc Consistency Visualization")
        info_label.setFont(QFont('Segoe UI', 11, QFont.Bold))
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet(f"color: {self.colors['highlight']}; padding: 3px;")
        parent_layout.addWidget(info_label)

        desc_label = QLabel(
            "Shows AC-3 algorithm steps:\n"
            "• Domain reductions • Arcs processed • Values eliminated"
        )
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("padding: 4px; font-size: 8pt; color: #cfe7ff;")
        parent_layout.addWidget(desc_label)

        arc_group = QGroupBox("📋 AC-3 Algorithm Steps")
        arc_layout = QVBoxLayout()
        self.arc_viz_text = QTextEdit()
        self.arc_viz_text.setReadOnly(True)
        self.arc_viz_text.setFont(QFont('Consolas', 8))
        arc_layout.addWidget(self.arc_viz_text)
        arc_group.setLayout(arc_layout)
        parent_layout.addWidget(arc_group)

        domain_group = QGroupBox("🎯 Current Domains")
        domain_layout = QVBoxLayout()
        self.domain_text = QTextEdit()
        self.domain_text.setReadOnly(True)
        self.domain_text.setFont(QFont('Consolas', 8))
        domain_layout.addWidget(self.domain_text)
        domain_group.setLayout(domain_layout)
        parent_layout.addWidget(domain_group)

        btn_clear_arc = QPushButton("🧹 Clear Arc Consistency Log")
        btn_clear_arc.clicked.connect(self.clear_arc_log)
        parent_layout.addWidget(btn_clear_arc)

        self.arc_viz_text.append("⏳ Waiting for Arc Consistency algorithm to run...")
        self.arc_viz_text.append("Click 'Solve with Arc Consistency' to see the visualization!")

    def clear_arc_log(self):
        self.arc_viz_text.clear()
        self.domain_text.clear()
        self.log("🧹 Arc Consistency log cleared")

    def validate_input(self, row, col):
        """Real-time validation when user edits a cell."""
        cell = self.cells.get((row, col))
        if cell is None:
            return

        value = cell.text().strip()
        if value == "":
            self.board[row][col] = 0
            cell.setStyleSheet(f"""
                QLineEdit {{
                    background-color: {self.colors['cell_bg']};
                    border: 1px solid {self.colors['accent']};
                    color: {self.colors['text']};
                }}
            """)
            return

        if not value.isdigit():
            cell.setText("")
            return

        num = int(value)
        if num < 1 or num > 9:
            cell.setText("")
            return

        old_value = self.board[row][col]
        self.board[row][col] = 0
        if not self.is_valid_placement(row, col, num):
            self.board[row][col] = old_value
            cell.setStyleSheet(f"""
                QLineEdit {{
                    background-color: {self.colors['invalid']};
                    border: 2px solid #ff4757;
                    color: white;
                    font-weight: bold;
                }}
            """)
            self.log(f"⚠️ Invalid: {num} at ({row+1},{col+1}) violates constraints!")
        else:
            self.board[row][col] = num
            cell.setStyleSheet(f"""
                QLineEdit {{
                    background-color: {self.colors['user_input']};
                    border: 2px solid {self.colors['success']};
                    color: white;
                    font-weight: bold;
                }}
            """)
            self.log(f"✅ Valid: {num} placed at ({row+1},{col+1})")

        self.update_stats()

    def is_valid_placement(self, row, col, num):
        """Check whether placing num at (row, col) violates Sudoku constraints."""
        for j in range(9):
            if self.board[row][j] == num:
                return False
        for i in range(9):
            if self.board[i][col] == num:
                return False
        br = (row // 3) * 3
        bc = (col // 3) * 3
        for i in range(br, br + 3):
            for j in range(bc, bc + 3):
                if self.board[i][j] == num:
                    return False
        return True

    def generate_puzzle(self):
        """Generate a puzzle using the imported generator (or stub)."""
        if self.solving:
            return
        difficulty = self.difficulty_combo.currentText()
        self.log(f"🎲 Generating {difficulty} puzzle...")
        try:
            board = generate_random_puzzle(difficulty)
            if not (isinstance(board, list) and len(board) == 9 and all(len(r) == 9 for r in board)):
                raise ValueError("Invalid board returned by generator")
            self.board = [row[:] for row in board]
            self.original_board = [row[:] for row in board]
            self.display_board()
            self.log(f"✅ {difficulty.capitalize()} puzzle generated successfully!")
            self.update_stats()
            self.clear_arc_log()
        except Exception as e:
            self.log(f"❌ Generator error: {e}")
            QMessageBox.critical(self, "Generator Error", f"Could not generate puzzle: {e}")

    def solve_with_arc_consistency(self):
        if self.solving:
            return
        self.solving = True
        self.tabs.setCurrentIndex(1)
        self.arc_viz_text.clear()
        self.domain_text.clear()
        self.log("🔗 Starting Arc Consistency (AC-3) algorithm...")
        self.arc_viz_text.append("=" * 60)
        self.arc_viz_text.append("🔗 ARC CONSISTENCY ALGORITHM (AC-3)")
        self.arc_viz_text.append("=" * 60)
        self.arc_viz_text.append("")
        start_time = time.time()
        self.solver = SudokuSolver(self.board)
        try:
            success , steps = self.solver.solve_with_arc_consistency()
            self.solve_time = time.time() - start_time

            steps = getattr(self.solver, 'arc_consistency_steps', None)
            if steps:
                self.arc_viz_text.append(f"📊 Total steps recorded: {len(steps)}")
                self.arc_viz_text.append("")
                for n, s in enumerate(steps[:200], 1):
                    self.arc_viz_text.append(f"Step {n}: {s}")
                if len(steps) > 200:
                    self.arc_viz_text.append(f"... and {len(steps) - 200} more steps")

            domains = getattr(self.solver, 'domains', None)
            if domains:
                self.domain_text.append("🎯 FINAL DOMAIN STATE:")
                self.domain_text.append("=" * 40)
                for (row, col), domain in sorted(domains.items()):
                    if isinstance(domain, (set, list, tuple)):
                        dlist = sorted(domain)
                    else:
                        dlist = [domain]
                    if len(dlist) > 1:
                        self.domain_text.append(f"Cell ({row+1},{col+1}): {dlist}")

            if success:
                self.board = self.solver.get_board()
                self.display_board()
                self.log(f"✅ Solved with AC-3 in {self.solve_time:.3f}s!")
                self.arc_viz_text.append("")
                self.arc_viz_text.append("=" * 60)
                self.arc_viz_text.append("✅ SUCCESS! Puzzle solved completely!")
                self.arc_viz_text.append("=" * 60)
                QMessageBox.information(self, "Success!", f"Puzzle solved using Arc Consistency in {self.solve_time:.3f} seconds!")
            else:
                self.log("⚠️ AC-3 reduced domains but didn't solve completely.")
                self.arc_viz_text.append("")
                self.arc_viz_text.append("⚠️ Arc Consistency reduced the puzzle but didn't solve it completely.")
                self.arc_viz_text.append("Try the Hybrid approach (AC-3 + Backtracking)!")
                QMessageBox.warning(self, "Incomplete", "Arc Consistency reduced the puzzle but didn't solve it completely.\nTry hybrid approach!")
        except Exception as e:
            self.log(f"❌ Error during AC-3: {e}")
            self.arc_viz_text.append(f"❌ ERROR: {e}")
            QMessageBox.critical(self, "Error", f"An error occurred: {e}")
        self.solving = False
        self.update_stats()

    def solve_with_backtracking(self):
        if self.solving:
            return
        self.solving = True
        self.log("⏮️ Starting Backtracking algorithm...")
        start_time = time.time()
        self.solver = SudokuSolver(self.board)
        try:
            success = self.solver.solve_with_backtracking()
            self.solve_time = time.time() - start_time
            if success:
                self.board = self.solver.get_board()
                self.display_board()
                self.log(f"✅ Solved with Backtracking in {self.solve_time:.3f}s!")
                QMessageBox.information(self, "Success!", f"Puzzle solved in {self.solve_time:.3f} seconds!")
            else:
                self.log("❌ No solution exists for this puzzle!")
                QMessageBox.critical(self, "No Solution", "This puzzle has no valid solution.")
        except Exception as e:
            self.log(f"❌ Error during backtracking: {e}")
            QMessageBox.critical(self, "Error", f"An error occurred: {e}")
        self.solving = False
        self.update_stats()

    def solve_hybrid(self):
        if self.solving:
            return
        self.solving = True
        self.tabs.setCurrentIndex(1)
        self.arc_viz_text.clear()
        self.domain_text.clear()
        self.log("⚡ Starting Hybrid approach (AC-3 + Backtracking)...")
    
        self.arc_viz_text.append("=" * 60)
        self.arc_viz_text.append("⚡ HYBRID SOLVER (AC-3 + BACKTRACKING)")
        self.arc_viz_text.append("=" * 60)
        self.arc_viz_text.append("")
        
        start_time = time.time()
        self.solver = SudokuSolver(self.board)
        try:
            self.log("  → Step 1: Applying Arc Consistency...")
            self.arc_viz_text.append("📍 PHASE 1: Arc Consistency (AC-3)")
            self.arc_viz_text.append("-" * 60)
            
            self.solver.solve_with_arc_consistency()
            
            # Display AC-3 steps
            steps = getattr(self.solver, 'arc_consistency_steps', None)
            if steps:
                self.arc_viz_text.append(f"📊 Total AC-3 steps recorded: {len(steps)}")
                self.arc_viz_text.append("")
                for n, s in enumerate(steps[:200], 1):
                    self.arc_viz_text.append(f"Step {n}: {s}")
                if len(steps) > 200:
                    self.arc_viz_text.append(f"... and {len(steps) - 200} more steps")
                self.arc_viz_text.append("")
            
            # Display domains after AC-3
            domains = getattr(self.solver, 'domains', None)
            if domains:
                self.domain_text.append("🎯 DOMAINS AFTER AC-3:")
                self.domain_text.append("=" * 40)
                for (row, col), domain in sorted(domains.items()):
                    if isinstance(domain, (set, list, tuple)):
                        dlist = sorted(domain)
                    else:
                        dlist = [domain]
                    if len(dlist) > 1:
                        self.domain_text.append(f"Cell ({row+1},{col+1}): {dlist}")
                self.domain_text.append("")
            
            # Check if AC-3 solved it completely
            if not getattr(self.solver, 'is_complete', lambda: False)():
                self.log("  → Step 2: Applying Backtracking...")
                self.arc_viz_text.append("=" * 60)
                self.arc_viz_text.append("📍 PHASE 2: Backtracking Search")
                self.arc_viz_text.append("-" * 60)
                self.arc_viz_text.append("AC-3 didn't solve completely. Starting backtracking...")
                self.arc_viz_text.append("")
                
                self.solver.solve_with_backtracking()
                
                # Display backtracking steps
                bt_steps = getattr(self.solver, 'backtrack_steps', None)
                if bt_steps:
                    self.arc_viz_text.append(f"📊 Backtracking steps: {len(bt_steps)}")
                    self.arc_viz_text.append("")
                    for n, s in enumerate(bt_steps[:100], 1):
                        self.arc_viz_text.append(f"BT-{n}: {s}")
                    if len(bt_steps) > 100:
                        self.arc_viz_text.append(f"... and {len(bt_steps) - 100} more backtracking steps")
            else:
                self.arc_viz_text.append("=" * 60)
                self.arc_viz_text.append("✅ AC-3 SOLVED IT COMPLETELY!")
                self.arc_viz_text.append("No backtracking needed!")
                self.arc_viz_text.append("=" * 60)
            
            self.solve_time = time.time() - start_time
            self.board = self.solver.get_board()
            self.display_board()
            
            self.arc_viz_text.append("")
            self.arc_viz_text.append("=" * 60)
            self.arc_viz_text.append("✅ SUCCESS! Puzzle solved completely!")
            self.arc_viz_text.append(f"⏱️  Total time: {self.solve_time:.3f} seconds")
            self.arc_viz_text.append("=" * 60)
            
            self.log(f"✅ Solved with Hybrid approach in {self.solve_time:.3f}s!")
            QMessageBox.information(self, "Success!", f"Puzzle solved in {self.solve_time:.3f} seconds!")
            
        except Exception as e:
            self.log(f"❌ Error during hybrid solve: {e}")
            self.arc_viz_text.append(f"❌ ERROR: {e}")
            QMessageBox.critical(self, "Error", f"An error occurred: {e}")
        
        self.solving = False
        self.update_stats()

    def clear_board(self):
        if self.solving:
            return
        self.board = [[0] * 9 for _ in range(9)]
        self.original_board = [[0] * 9 for _ in range(9)]
        self.display_board()
        self.log("🗑️ Board cleared successfully!")
        self.update_stats()
        self.clear_arc_log()

    def validate_board_action(self):
        is_valid, message = validate_board(self.board)
        if is_valid:
            self.log("✅ Board is valid!")
            QMessageBox.information(self, "Valid Board", "✅ The current board is valid!")
        else:
            self.log(f"❌ Invalid board: {message}")
            QMessageBox.critical(self, "Invalid Board", f"❌ {message}")

    def get_hint(self):
        if self.solving:
            return
        self.log("💡 Calculating smart hint...")
        for i in range(9):
            for j in range(9):
                if self.board[i][j] == 0:
                    for num in range(1, 10):
                        if self.is_valid_placement(i, j, num):
                            self.log(f"💡 Hint: Try placing {num} at ({i+1},{j+1})")
                            cell = self.cells[(i, j)]
                            cell.setStyleSheet(f"""
                                QLineEdit {{
                                    background-color: {self.colors['success']};
                                    border: 3px solid #059669;
                                    color: white;
                                    font-weight: bold;
                                }}
                            """)
                            def restore_style(c=cell):
                                c.setStyleSheet(f"""
                                    QLineEdit {{
                                        background-color: {self.colors['cell_bg']};
                                        border: 1px solid {self.colors['accent']};
                                        color: {self.colors['text']};
                                    }}
                                """)
                            QTimer.singleShot(1500, restore_style)
                            return
        self.log("💡 No obvious hints available - puzzle might be complete!")

    def display_board(self):
        """Update UI cells to reflect self.board & original_board."""
        for i in range(9):
            for j in range(9):
                cell = self.cells[(i, j)]
                cell.blockSignals(True)
                val = self.board[i][j]
                if val != 0:
                    cell.setText(str(val))
                    if self.original_board[i][j] != 0:
                        # pre-filled (immutable)
                        cell.setStyleSheet(f"""
                            QLineEdit {{
                                background-color: {self.colors['pre_filled']};
                                color: white;
                                font-weight: bold;
                                border: 1px solid #ff3b30;
                            }}
                        """)
                        cell.setReadOnly(True)
                    else:
                        # user filled
                        cell.setStyleSheet(f"""
                            QLineEdit {{
                                background-color: {self.colors['user_input']};
                                color: white;
                                font-weight: bold;
                                border: 1px solid #0590d8;
                            }}
                        """)
                        cell.setReadOnly(False)
                else:
                    # empty
                    cell.setText("")
                    cell.setStyleSheet(f"""
                        QLineEdit {{
                            background-color: {self.colors['cell_bg']};
                            border: 1px solid {self.colors['accent']};
                            color: {self.colors['text']};
                        }}
                    """)
                    cell.setReadOnly(False)
                cell.blockSignals(False)
        self.update_stats()

    def update_stats(self):
        filled_cells = sum(1 for r in self.board for v in r if v != 0)
        empty_cells = 81 - filled_cells
        completion = (filled_cells / 81) * 100
        stats = (
            f"╔═══════════════════════════════════╗\n"
            f"║      PUZZLE STATISTICS            ║\n"
            f"╚═══════════════════════════════════╝\n\n"
            f"  📊 Progress:      {completion:.1f}%\n"
            f"  ✅ Filled:        {filled_cells} / 81\n"
            f"  ⬜ Empty:         {empty_cells}\n"
            f"  ⏱️  Last Solve:    {self.solve_time:.4f}s\n\n"
            f"  {'🎉 COMPLETE!' if empty_cells == 0 else '⏳ In Progress'}\n"
        )
        self.stats_text.setText(stats)

    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        self.log_text.verticalScrollBar().setValue(self.log_text.verticalScrollBar().maximum())


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    win = SudokuGUI()
    win.show()
    sys.exit(app.exec_())