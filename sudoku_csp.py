"""
Sudoku CSP Solver - Core Logic
Implements Constraint Satisfaction Problem solving for Sudoku
with Arc Consistency (AC-3 algorithm) and Backtracking
"""

import copy
from typing import List, Set, Tuple, Dict, Optional
import time


class SudokuCSP:
    """
    Core CSP implementation for Sudoku puzzle solving
    Uses Arc Consistency (AC-3) and Backtracking algorithms
    """
    
    def __init__(self):
        self.size = 9  # Standard Sudoku grid size
        self.box_size = 3  # 3x3 subgrid size
        self.domains: Dict[Tuple[int, int], Set[int]] = {}
        self.grid: List[List[int]] = [[0] * 9 for _ in range(9)]
        self.arcs: List[Tuple[Tuple[int, int], Tuple[int, int]]] = []
        self.arc_consistency_log: List[str] = []  # Log for visualization
        self.iterations = 0
        
    def initialize_domains(self, grid: List[List[int]]) -> None:
        """
        Initialize domains for each cell based on initial grid state
        Pre-filled cells have singleton domains, empty cells have [1-9]
        """
        self.grid = [row[:] for row in grid]
        self.domains.clear()
        
        for i in range(self.size):
            for j in range(self.size):
                if grid[i][j] != 0:
                    # Pre-filled cell - singleton domain
                    self.domains[(i, j)] = {grid[i][j]}
                else:
                    # Empty cell - full domain
                    self.domains[(i, j)] = set(range(1, 10))
    
    def create_arcs(self) -> None:
        """
        Create all binary constraint arcs between related cells
        Arcs exist between cells in same row, column, or 3x3 box
        """
        self.arcs.clear()
        
        for i in range(self.size):
            for j in range(self.size):
                cell = (i, j)
                
                # Row arcs
                for k in range(self.size):
                    if k != j:
                        self.arcs.append((cell, (i, k)))
                
                # Column arcs
                for k in range(self.size):
                    if k != i:
                        self.arcs.append((cell, (k, j)))
                
                # Box arcs
                box_row, box_col = 3 * (i // 3), 3 * (j // 3)
                for bi in range(box_row, box_row + 3):
                    for bj in range(box_col, box_col + 3):
                        if (bi, bj) != cell:
                            self.arcs.append((cell, (bi, bj)))
    
    def revise(self, xi: Tuple[int, int], xj: Tuple[int, int]) -> bool:
        """
        Revise domain of Xi to make it arc-consistent with Xj
        Remove values from Xi's domain that have no consistent value in Xj's domain
        
        Returns: True if domain of Xi was revised (reduced)
        """
        revised = False
        domain_xi = self.domains[xi].copy()
        
        for value in domain_xi:
            # Check if there exists a consistent value in Xj's domain
            if len(self.domains[xj]) == 1 and value in self.domains[xj]:
                # Xj has only one value and it conflicts with this value
                self.domains[xi].remove(value)
                revised = True
                self.arc_consistency_log.append(
                    f"Removed {value} from cell {xi} due to conflict with {xj}"
                )
        
        return revised
    
    def ac3(self) -> bool:
        """
        AC-3 Algorithm: Enforce arc consistency across all arcs
        
        Returns: True if arc consistency achieved, False if inconsistency detected
        """
        self.arc_consistency_log.clear()
        self.arc_consistency_log.append("=== Starting AC-3 Algorithm ===")
        
        # Initialize queue with all arcs
        queue = self.arcs.copy()
        
        while queue:
            xi, xj = queue.pop(0)
            
            if self.revise(xi, xj):
                # Domain of Xi was revised
                if len(self.domains[xi]) == 0:
                    # Domain became empty - inconsistency detected
                    self.arc_consistency_log.append(
                        f"FAILURE: Domain of {xi} became empty!"
                    )
                    return False
                
                # Add all arcs (xk, xi) back to queue where xk is neighbor of xi
                for xk, x_target in self.arcs:
                    if x_target == xi and xk != xj:
                        queue.append((xk, xi))
        
        self.arc_consistency_log.append("=== AC-3 Completed Successfully ===")
        return True
    
    def update_grid_from_domains(self) -> int:
        """
        Update grid with values from singleton domains
        
        Returns: Number of cells filled
        """
        filled = 0
        for i in range(self.size):
            for j in range(self.size):
                if len(self.domains[(i, j)]) == 1 and self.grid[i][j] == 0:
                    value = list(self.domains[(i, j)])[0]
                    self.grid[i][j] = value
                    filled += 1
        return filled
    
    def solve_with_arc_consistency(self) -> Tuple[bool, List[List[int]]]:
        """
        Main solving method using AC-3 + Backtracking
        
        Returns: (success, solved_grid)
        """
        self.create_arcs()
        
        # Apply AC-3
        if not self.ac3():
            return False, self.grid
        
        # Update grid with singleton domains
        self.update_grid_from_domains()
        
        # If not fully solved, use backtracking
        if not self.is_complete():
            success = self.backtrack()
            return success, self.grid
        
        return True, self.grid
    
    def is_complete(self) -> bool:
        """Check if all cells are filled"""
        for i in range(self.size):
            for j in range(self.size):
                if self.grid[i][j] == 0:
                    return False
        return True
    
    def is_valid_placement(self, row: int, col: int, num: int) -> bool:
        """
        Check if placing num at (row, col) violates any constraints
        """
        # Check row
        for j in range(self.size):
            if j != col and self.grid[row][j] == num:
                return False
        
        # Check column
        for i in range(self.size):
            if i != row and self.grid[i][col] == num:
                return False
        
        # Check 3x3 box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if (i, j) != (row, col) and self.grid[i][j] == num:
                    return False
        
        return True
    
    def find_empty_cell(self) -> Optional[Tuple[int, int]]:
        """
        Find next empty cell using Minimum Remaining Values (MRV) heuristic
        Select cell with smallest domain
        """
        min_domain_size = 10
        best_cell = None
        
        for i in range(self.size):
            for j in range(self.size):
                if self.grid[i][j] == 0:
                    domain_size = len(self.domains[(i, j)])
                    if domain_size < min_domain_size:
                        min_domain_size = domain_size
                        best_cell = (i, j)
        
        return best_cell
    
    def backtrack(self) -> bool:
        """
        Backtracking algorithm with forward checking
        """
        self.iterations += 1
        
        # Find empty cell
        empty = self.find_empty_cell()
        if empty is None:
            return True  # All cells filled
        
        row, col = empty
        
        # Try values from domain
        for num in sorted(self.domains[(row, col)]):
            if self.is_valid_placement(row, col, num):
                # Make move
                self.grid[row][col] = num
                old_domains = copy.deepcopy(self.domains)
                self.domains[(row, col)] = {num}
                
                # Forward checking: reduce domains of neighbors
                if self.forward_check(row, col, num):
                    if self.backtrack():
                        return True
                
                # Undo move
                self.grid[row][col] = 0
                self.domains = old_domains
        
        return False
    
    def forward_check(self, row: int, col: int, num: int) -> bool:
        """
        Forward checking: remove num from domains of neighbors
        Returns False if any domain becomes empty
        """
        # Check row
        for j in range(self.size):
            if j != col and num in self.domains[(row, j)]:
                self.domains[(row, j)].remove(num)
                if len(self.domains[(row, j)]) == 0 and self.grid[row][j] == 0:
                    return False
        
        # Check column
        for i in range(self.size):
            if i != row and num in self.domains[(i, col)]:
                self.domains[(i, col)].remove(num)
                if len(self.domains[(i, col)]) == 0 and self.grid[i][col] == 0:
                    return False
        
        # Check box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if (i, j) != (row, col) and num in self.domains[(i, j)]:
                    self.domains[(i, j)].remove(num)
                    if len(self.domains[(i, j)]) == 0 and self.grid[i][j] == 0:
                        return False
        
        return True
    
    def validate_puzzle(self, grid: List[List[int]]) -> Tuple[bool, str]:
        """
        Validate if puzzle is solvable using backtracking
        
        Returns: (is_valid, message)
        """
        # Check basic constraints
        for i in range(9):
            for j in range(9):
                if grid[i][j] != 0:
                    num = grid[i][j]
                    grid[i][j] = 0  # Temporarily remove
                    if not self.is_valid_placement_static(grid, i, j, num):
                        return False, f"Invalid number {num} at ({i}, {j})"
                    grid[i][j] = num  # Restore
        
        # Try to solve
        test_csp = SudokuCSP()
        test_csp.initialize_domains(grid)
        success, _ = test_csp.solve_with_arc_consistency()
        
        if success:
            return True, "Puzzle is valid and solvable"
        else:
            return False, "Puzzle is unsolvable"
    
    @staticmethod
    def is_valid_placement_static(grid: List[List[int]], row: int, col: int, num: int) -> bool:
        """Static method to check validity without instance state"""
        # Check row
        for j in range(9):
            if j != col and grid[row][j] == num:
                return False
        
        # Check column
        for i in range(9):
            if i != row and grid[i][col] == num:
                return False
        
        # Check box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if (i, j) != (row, col) and grid[i][j] == num:
                    return False
        
        return True
    
    def get_arc_consistency_tree(self) -> List[str]:
        """Return the arc consistency log for visualization"""
        return self.arc_consistency_log