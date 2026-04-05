# game.py
from constants import BOARD_SIZE, EMPTY, BLACK, WHITE, DIRECTIONS

class OthelloGame:
    """Core game logic for Othello/Reversi"""
    
    def __init__(self):
        self.board = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.current_player = BLACK  # Human starts
        self._initialize_board()
    
    def _initialize_board(self):
        """Set up the starting position"""
        mid = BOARD_SIZE // 2
        self.board[mid-1][mid-1] = WHITE
        self.board[mid-1][mid] = BLACK
        self.board[mid][mid-1] = BLACK
        self.board[mid][mid] = WHITE
    
    def is_valid_move(self, board, player, row, col):
        """Check if a move is valid for the given player"""
        if board[row][col] != EMPTY:
            return False
        
        for dr, dc in DIRECTIONS:
            r, c = row + dr, col + dc
            if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == (3 - player):
                while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                    if board[r][c] == player:
                        return True
                    elif board[r][c] == EMPTY:
                        break
                    r += dr
                    c += dc
        return False
    
    def get_valid_moves(self, board, player):
        """Return list of all valid moves for a player"""
        moves = []
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if self.is_valid_move(board, player, i, j):
                    moves.append((i, j))
        return moves
    
    def make_move(self, board, player, row, col):
        """Execute a move and flip captured pieces"""
        if not self.is_valid_move(board, player, row, col):
            return False
        
        board[row][col] = player
        
        for dr, dc in DIRECTIONS:
            r, c = row + dr, col + dc
            to_flip = []
            
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == (3 - player):
                to_flip.append((r, c))
                r += dr
                c += dc
            
            if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
                for (fr, fc) in to_flip:
                    board[fr][fc] = player
        
        return True
    
    def has_valid_moves(self, board, player):
        """Check if player has any valid moves"""
        return len(self.get_valid_moves(board, player)) > 0
    
    def is_game_over(self, board):
        """Check if game has ended (no moves for either player)"""
        return (not self.has_valid_moves(board, BLACK) and 
                not self.has_valid_moves(board, WHITE))
    
    def get_winner(self, board):
        """Determine winner or tie"""
        black_count = sum(row.count(BLACK) for row in board)
        white_count = sum(row.count(WHITE) for row in board)
        
        if black_count > white_count:
            return BLACK
        elif white_count > black_count:
            return WHITE
        else:
            return EMPTY  # Tie
    
    def get_score(self, board):
        """Return tuple (black_count, white_count)"""
        black_count = sum(row.count(BLACK) for row in board)
        white_count = sum(row.count(WHITE) for row in board)
        return black_count, white_count
    
    def copy(self):
        """Create a deep copy of the game state"""
        import copy
        new_game = OthelloGame()
        new_game.board = copy.deepcopy(self.board)
        new_game.current_player = self.current_player
        return new_game
