from collections import deque

class SudokuCSP:
    def __init__(self):
        self.variables = [(i, j, k) for i in range(9) for j in range(3) for k in range(3)]
        self._neighbors_cache = {}
        
    def get_neighbors(self, var):
        if var not in self._neighbors_cache:
            self._neighbors_cache[var] = self._compute_neighbors(var)
        return self._neighbors_cache[var]
    
    def _compute_neighbors(self, var):
        i, j, k = var
        neighbors = set()
        
        for row in range(3):
            for col in range(3):
                if (i, row, col) != var:
                    neighbors.add((i, row, col))
        
        global_row = (i // 3) * 3 + j
        for square in range(9):
            local_row = global_row - (square // 3) * 3
            if 0 <= local_row < 3:
                for col in range(3):
                    cell = (square, local_row, col)
                    if cell != var:
                        neighbors.add(cell)
        
        global_col = (i % 3) * 3 + k
        for square in range(9):
            local_col = global_col - (square % 3) * 3
            if 0 <= local_col < 3:
                for row in range(3):
                    cell = (square, row, local_col)
                    if cell != var:
                        neighbors.add(cell)
        
        return list(neighbors)
    
    def is_consistent(self, xi, x, xj, y):
        if xj in self.get_neighbors(xi):
            return x != y
        return True


def solve_sudoku(initial_board, csp, unary_constraints):
    board_after_ac = Arc_Consistency(initial_board, csp, unary_constraints)
    
    if board_after_ac is False:
        return False
    
    return backtrack(board_after_ac, csp)


def backtrack(board, csp):
    if is_complete(board):
        return board
    
    var = select_unassigned_variable(board, csp)
    if var is None:
        return board
    
    i, j, k = var
    
    for value in board[i][j][k]:
        if is_value_consistent(board, csp, var, value):
            old_domain = board[i][j][k][:]
            board[i][j][k] = [value]
            
            inferences = inference(board, csp, var)
            
            if inferences is not False:
                result = backtrack(board, csp)
                if result is not False:
                    return result
            
            restore_domains(board, inferences)
            board[i][j][k] = old_domain
    
    return False


def is_complete(board):
    for i in range(9):
        for j in range(3):
            for k in range(3):
                if len(board[i][j][k]) != 1:
                    return False
    return True


def select_unassigned_variable(board, csp):
    min_domain_size = float('inf')
    best_var = None
    
    for var in csp.variables:
        i, j, k = var
        domain_size = len(board[i][j][k])
        if domain_size > 1 and domain_size < min_domain_size:
            min_domain_size = domain_size
            best_var = var
    
    return best_var


def is_value_consistent(board, csp, var, value):
    i, j, k = var
    
    for neighbor in csp.get_neighbors(var):
        ni, nj, nk = neighbor
        neighbor_domain = board[ni][nj][nk]
        
        if len(neighbor_domain) == 1 and neighbor_domain[0] == value:
            return False
    
    return True


def inference(board, csp, var):
    saved_domains = {}
    queue = deque()
    
    for neighbor in csp.get_neighbors(var):
        queue.append((neighbor, var))
    
    while queue:
        xi, xj = queue.popleft()
        
        if revise(board, csp, xi, xj):
            i, j, k = xi
            
            if xi not in saved_domains:
                saved_domains[xi] = board[i][j][k][:]
            
            if not board[i][j][k]:
                return False
            
            for xk in csp.get_neighbors(xi):
                if xk != xj:
                    queue.append((xk, xi))
    
    return saved_domains


def restore_domains(board, saved_domains):
    if saved_domains is False:
        return
    
    for var, domain in saved_domains.items():
        i, j, k = var
        board[i][j][k] = domain


def Arc_Consistency(initial_board, csp, unary_constraints):
    copy_board = copy(initial_board)
    
    for cell, value in unary_constraints.items():
        i, j, k = cell
        copy_board[i][j][k] = [value]
    
    queue = deque()
    for var in csp.variables:
        for neighbor in csp.get_neighbors(var):
            queue.append((var, neighbor))
    
    while queue:
        xi, xj = queue.popleft()
        if revise(copy_board, csp, xi, xj):
            i, j, k = xi
            if not copy_board[i][j][k]:
                return False
            
            for xk in csp.get_neighbors(xi):
                if xk != xj:
                    queue.append((xk, xi))
    return copy_board


def revise(board, csp, xi, xj):
    revised = False
    
    i, j, k = xi
    domain_xi = board[i][j][k]
    
    i2, j2, k2 = xj
    domain_xj = board[i2][j2][k2]
    
    for x in domain_xi[:]:
        if not any(csp.is_consistent(xi, x, xj, y) for y in domain_xj):
            domain_xi.remove(x)
            revised = True
    
    return revised


def copy(board):
    return [
        [
            [val for val in cell] 
            for cell in row
        ] 
        for row in board
    ]