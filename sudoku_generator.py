"""
Sudoku Puzzle Generator
Generates random solvable Sudoku puzzles of varying difficulty
Uses backtracking to ensure puzzles are valid and solvable
"""

import random
from typing import List
from sudoku_csp import SudokuCSP


class SudokuGenerator:
    """
    Generates valid Sudoku puzzles with different difficulty levels
    """
    
    def __init__(self):
        self.size = 9
    
    def generate_puzzle(self, difficulty: str = "medium") -> List[List[int]]:
        """
        Generate a random solvable Sudoku puzzle
        
        Args:
            difficulty: "easy", "medium", or "hard"
        
        Returns: 9x9 grid with some cells filled
        """
        # Start with empty grid
        grid = [[0] * 9 for _ in range(9)]
        
        # Fill diagonal 3x3 boxes first (they don't conflict)
        self._fill_diagonal_boxes(grid)
        
        # Solve the rest using backtracking
        self._solve_grid(grid)
        
        # Remove numbers based on difficulty
        self._remove_numbers(grid, difficulty)
        
        return grid
    
    def _fill_diagonal_boxes(self, grid: List[List[int]]) -> None:
        """
        Fill the three diagonal 3x3 boxes with random valid numbers
        These boxes don't affect each other
        """
        for box in range(0, 9, 3):
            self._fill_box(grid, box, box)
    
    def _fill_box(self, grid: List[List[int]], row: int, col: int) -> None:
        """Fill a 3x3 box starting at (row, col) with random numbers 1-9"""
        numbers = list(range(1, 10))
        random.shuffle(numbers)
        
        idx = 0
        for i in range(3):
            for j in range(3):
                grid[row + i][col + j] = numbers[idx]
                idx += 1
    
    def _solve_grid(self, grid: List[List[int]]) -> bool:
        """
        Solve the partially filled grid using backtracking
        """
        empty = self._find_empty(grid)
        if empty is None:
            return True
        
        row, col = empty
        numbers = list(range(1, 10))
        random.shuffle(numbers)  # Randomize for variation
        
        for num in numbers:
            if self._is_valid(grid, row, col, num):
                grid[row][col] = num
                
                if self._solve_grid(grid):
                    return True
                
                grid[row][col] = 0
        
        return False
    
    def _find_empty(self, grid: List[List[int]]) -> tuple:
        """Find an empty cell in the grid"""
        for i in range(9):
            for j in range(9):
                if grid[i][j] == 0:
                    return (i, j)
        return None
    
    def _is_valid(self, grid: List[List[int]], row: int, col: int, num: int) -> bool:
        """Check if placing num at (row, col) is valid"""
        # Check row
        if num in grid[row]:
            return False
        
        # Check column
        if num in [grid[i][col] for i in range(9)]:
            return False
        
        # Check 3x3 box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if grid[i][j] == num:
                    return False
        
        return True
    
    def _remove_numbers(self, grid: List[List[int]], difficulty: str) -> None:
        """
        Remove numbers from solved grid based on difficulty
        Ensures the puzzle remains solvable with unique solution
        """
        # Determine how many cells to remove
        remove_count = {
            "easy": 30,      # ~35 cells filled
            "medium": 45,    # ~36 cells filled  
            "hard": 55       # ~26 cells filled
        }
        
        count = remove_count.get(difficulty, 45)
        
        # Create list of all cell positions
        cells = [(i, j) for i in range(9) for j in range(9)]
        random.shuffle(cells)
        
        removed = 0
        for row, col in cells:
            if removed >= count:
                break
            
            # Backup the value
            backup = grid[row][col]
            grid[row][col] = 0
            
            # Check if puzzle still has unique solution
            if self._count_solutions(grid) == 1:
                removed += 1
            else:
                # Restore if multiple solutions exist
                grid[row][col] = backup
    
    def _count_solutions(self, grid: List[List[int]], limit: int = 2) -> int:
        """
        Count number of solutions (up to limit)
        Used to ensure unique solution
        """
        grid_copy = [row[:] for row in grid]
        return self._count_solutions_helper(grid_copy, 0, limit)
    
    def _count_solutions_helper(self, grid: List[List[int]], count: int, limit: int) -> int:
        """Helper for counting solutions with early termination"""
        if count >= limit:
            return count
        
        empty = self._find_empty(grid)
        if empty is None:
            return count + 1
        
        row, col = empty
        
        for num in range(1, 10):
            if self._is_valid(grid, row, col, num):
                grid[row][col] = num
                count = self._count_solutions_helper(grid, count, limit)
                grid[row][col] = 0
                
                if count >= limit:
                    return count
        
        return count


# Pre-defined puzzles for testing
SAMPLE_PUZZLES = {
    "easy": [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ],
    "medium": [
        [0, 0, 0, 6, 0, 0, 4, 0, 0],
        [7, 0, 0, 0, 0, 3, 6, 0, 0],
        [0, 0, 0, 0, 9, 1, 0, 8, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 5, 0, 1, 8, 0, 0, 0, 3],
        [0, 0, 0, 3, 0, 6, 0, 4, 5],
        [0, 4, 0, 2, 0, 0, 0, 6, 0],
        [9, 0, 3, 0, 0, 0, 0, 0, 0],
        [0, 2, 0, 0, 0, 0, 1, 0, 0]
    ],
    "hard": [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 3, 0, 8, 5],
        [0, 0, 1, 0, 2, 0, 0, 0, 0],
        [0, 0, 0, 5, 0, 7, 0, 0, 0],
        [0, 0, 4, 0, 0, 0, 1, 0, 0],
        [0, 9, 0, 0, 0, 0, 0, 0, 0],
        [5, 0, 0, 0, 0, 0, 0, 7, 3],
        [0, 0, 2, 0, 1, 0, 0, 0, 0],
        [0, 0, 0, 0, 4, 0, 0, 0, 9]
    ]
}