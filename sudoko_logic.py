"""
Sudoku CSP Solver - Core Logic Implementation
Fully compatible with the PyQt5 GUI.
"""

from typing import List, Tuple, Set, Dict, Optional
from collections import deque
import random
import copy

class SudokuSolver:
    def __init__(self, board: List[List[int]]):
        self.board = [row[:] for row in board]  # deep copy
        self.size = 9
        self.box_size = 3
        self.domains: Dict[Tuple[int,int], Set[int]] = {}
        self.arc_consistency_steps: List[str] = []
        self.backtrack_steps: List[str] = []
        self.initialize_domains()

    def is_valid_move(self, row: int, col: int, num: int) -> bool:
        if any(self.board[row][j] == num for j in range(9)):
            return False
        if any(self.board[i][col] == num for i in range(9)):
            return False

        br, bc = 3 * (row // 3), 3 * (col // 3)
        for i in range(br, br+3):
            for j in range(bc, bc+3):
                if self.board[i][j] == num:
                    return False
        return True

    def initialize_domains(self):
        for r in range(9):
            for c in range(9):
                if self.board[r][c] != 0:
                    self.domains[(r, c)] = {self.board[r][c]}
                else:
                    self.domains[(r, c)] = set(range(1, 10))

    def get_all_arcs(self):
        arcs = []
        for r in range(9):
            for c in range(9):
                cell = (r, c)
                for j in range(9):
                    if j != c:
                        arcs.append((cell, (r, j)))
                for i in range(9):
                    if i != r:
                        arcs.append((cell, (i, c)))
                br, bc = 3 * (r // 3), 3 * (c // 3)
                for i in range(br, br+3):
                    for j in range(bc, bc+3):
                        if (i, j) != (r, c):
                            arcs.append((cell, (i, j)))
        return arcs

    def revise(self, xi: Tuple[int,int], xj: Tuple[int,int]) -> bool:
        revised = False
        to_remove = set()
        for val in self.domains[xi]:
            if all(val == v for v in self.domains[xj]):
                to_remove.add(val)
        if to_remove:
            self.domains[xi] -= to_remove
            revised = True
            self.arc_consistency_steps.append(f"Revise {xi} against {xj}, removed {to_remove}")
        return revised

    def ac3(self) -> bool:
        queue = deque(self.get_all_arcs())
        while queue:
            xi, xj = queue.popleft()
            if self.revise(xi, xj):
                if not self.domains[xi]:
                    return False  
                neighbors = set()
                r, c = xi
                for j in range(9):
                    if j != c:
                        neighbors.add((r, j))
                for i in range(9):
                    if i != r:
                        neighbors.add((i, c))
                br, bc = 3*(r//3), 3*(c//3)
                for i in range(br, br+3):
                    for j in range(bc, bc+3):
                        if (i,j) != xi and (i,j) != xj:
                            neighbors.add((i,j))
                for neighbor in neighbors:
                    queue.append((neighbor, xi))
        return True

    def apply_arc_consistency_to_board(self):
        for (r, c), vals in self.domains.items():
            if len(vals) == 1:
                self.board[r][c] = next(iter(vals))

    def solve_with_arc_consistency(self) -> bool:
        self.initialize_domains()
        ac3_result = self.ac3()
        self.apply_arc_consistency_to_board()
        if (self.is_complete() and ac3_result):
            return True , self.arc_consistency_steps
        return False , None 

    def find_empty_cell(self) -> Optional[Tuple[int,int]]:
        min_len = 10
        candidate = None
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0:
                    domain_size = len(self.domains.get((r,c), set(range(1,10))))
                    if domain_size < min_len:
                        min_len = domain_size
                        candidate = (r,c)
        return candidate

    def backtrack(self) -> bool:
        empty = self.find_empty_cell()
        if not empty:
            return True  
        r, c = empty

        domain = self.domains.get((r, c), set(range(1, 10)))
        for num in sorted(domain):
            if self.is_valid_move(r, c, num):
                self.board[r][c] = num
                self.backtrack_steps.append(f"Placed {num} at ({r},{c})")
                
                if self.backtrack():
                    return True

                self.board[r][c] = 0
                self.backtrack_steps.append(f"Backtracked at ({r},{c})")
        
        return False  


    def solve_with_backtracking(self) -> bool:
        return self.backtrack()

    def get_board(self) -> List[List[int]]:
        return [row[:] for row in self.board]

    def is_complete(self) -> bool:
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0 or not self.is_valid_move(r,c,self.board[r][c]):
                    return False
        return True


def generate_random_puzzle(difficulty: str = "medium") -> List[List[int]]:
    solver = SudokuSolver([[0]*9 for _ in range(9)])
    for k in range(0, 9, 3):
        nums = list(range(1,10))
        random.shuffle(nums)
        for i in range(3):
            for j in range(3):
                solver.board[k+i][k+j] = nums.pop()
    solver.initialize_domains()
    solver.solve_with_backtracking()
    board = solver.get_board()
    if difficulty == "easy":
        remove_count = random.randint(30, 40)
    elif difficulty == "medium":
        remove_count = random.randint(40, 50)
    else:
        remove_count = random.randint(50, 60)
    positions = [(r,c) for r in range(9) for c in range(9)]
    random.shuffle(positions)
    for i in range(remove_count):
        r, c = positions[i]
        board[r][c] = 0
    return board

def validate_board(board: List[List[int]]) -> Tuple[bool,str]:
    
    for r in range(9):
        seen = set()
        for v in board[r]:
            if v == 0: continue
            if v in seen: return False,f"Duplicate {v} in row {r+1}"
            seen.add(v)
    # columns
    for c in range(9):
        seen = set()
        for r in range(9):
            v = board[r][c]
            if v == 0: continue
            if v in seen: return False,f"Duplicate {v} in column {c+1}"
            seen.add(v)
    # boxes
    for br in range(0,9,3):
        for bc in range(0,9,3):
            seen = set()
            for i in range(3):
                for j in range(3):
                    v = board[br+i][bc+j]
                    if v == 0: continue
                    if v in seen: return False,f"Duplicate {v} in box ({br//3},{bc//3})"
                    seen.add(v)
    return True,"Valid board"
