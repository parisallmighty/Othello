# game.py
from constants import BOARD_SIZE, EMPTY, BLACK, WHITE, DIRECTIONS


class OthelloGame:
    def __init__(self):
        self.board = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        # Initial position
        self.board[3][3] = WHITE
        self.board[3][4] = BLACK
        self.board[4][3] = BLACK
        self.board[4][4] = WHITE
        self.current_player = BLACK  # Human starts

    def is_valid_move(self, board, player, row, col):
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
        moves = []
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if self.is_valid_move(board, player, i, j):
                    moves.append((i, j))
        return moves

    def make_move(self, board, player, row, col):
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

    def game_over(self, board):
        return (not self.get_valid_moves(board, BLACK) and not self.get_valid_moves(board, WHITE))

    def get_winner(self, board):
        black_count = sum(row.count(BLACK) for row in board)
        white_count = sum(row.count(WHITE) for row in board)
        if black_count > white_count:
            return BLACK
        elif white_count > black_count:
            return WHITE
        else:
            return EMPTY  # tie
