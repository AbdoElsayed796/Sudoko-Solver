from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QFrame
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
import sys

# Import your PyQt5 Mode classes directly (not their main functions)
from mode1_ai_solver import Mode1Controller
from mode2_user_input import Mode2Controller


class LauncherGUI(QWidget):
    BG_COLOR = "#1a1a2e"
    BUTTON_COLOR = "#e94560"
    BUTTON_HOVER = "#c23854"
    TEXT_COLOR = "#eaeaea"
    ACCENT_COLOR = "#533483"

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sudoku CSP Solver - Launcher")
        self.setFixedSize(600, 500)
        self.setStyleSheet(f"background-color: {self.BG_COLOR}; color: {self.TEXT_COLOR};")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        self.setLayout(layout)

        title = QLabel("🎮 Sudoku CSP Solver")
        title.setFont(QFont("Arial", 28, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel(
            "Alexandria University\n"
            "Faculty of Engineering\n"
            "Computer and Systems Engineering Program"
        )
        subtitle.setFont(QFont("Arial", 11))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(f"color: {self.ACCENT_COLOR};")
        layout.addWidget(subtitle)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color: {self.ACCENT_COLOR}; background-color: {self.ACCENT_COLOR}; height: 2px;")
        layout.addWidget(sep)

        mode_label = QLabel("Select Mode:")
        mode_label.setFont(QFont("Arial", 14, QFont.Bold))
        mode_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(mode_label)

        btn_row = QHBoxLayout()
        layout.addLayout(btn_row)

        def make_button(text, func):
            btn = QPushButton(text)
            btn.setFixedSize(200, 150)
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

        btn_row.addWidget(make_button(
            "Mode 1: AI Solver\n\n"
            "Watch AI solve puzzles\n"
            "with Arc Consistency",
            self.launch_mode1
        ))

        btn_row.addWidget(make_button(
            "Mode 2: User Input\n\n"
            "Input your own puzzle\n"
            "✨ BONUS: Real-time validation",
            self.launch_mode2
        ))

        features = QLabel(
            "✓ Arc Consistency (AC-3)\n"
            "✓ Backtracking with Forward Checking\n"
            "✓ MRV Heuristic\n"
            "✓ Real-time Constraint Validation (Bonus)"
        )
        features.setAlignment(Qt.AlignCenter)
        features.setFont(QFont("Arial", 10))
        layout.addWidget(features)

    def launch_mode1(self):
        # Close launcher and open Mode 1 window
        self.hide()
        self.mode1_window = Mode1Controller()
        self.mode1_window.show()

    def launch_mode2(self):
        # Close launcher and open Mode 2 window
        self.hide()
        self.mode2_window = Mode2Controller()
        self.mode2_window.show()


def main():
    print("="*60)
    print("Sudoku CSP Solver (PyQt5)")
    print("Alexandria University - Computer and Systems Engineering")
    print("="*60)

    app = QApplication(sys.argv)
    launcher = LauncherGUI()
    launcher.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
