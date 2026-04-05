# ai.py
# AI opponent using Minimax algorithm

import math
import copy
from constants import BOARD_SIZE, BLACK, WHITE, AI_MAX_DEPTH

class OthelloAI:
    """AI using Minimax with depth limit and heuristic evaluation"""
    
    def __init__(self, max_depth=AI_MAX_DEPTH):
        self.max_depth = max_depth

    def evaluate_board(self, board, ai_player):
        """
        Heuristic evaluation: material difference + corner control
        Positive score = good for AI, Negative = good for Human
        """
        ai_score = 0
        human_score = 0
        corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
        
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if board[i][j] == ai_player:
                    ai_score += 1
                    # Extra weight for corners
                    if (i, j) in corners:
                        ai_score += 3
                elif board[i][j] == (3 - ai_player):
                    human_score += 1
                    if (i, j) in corners:
                        human_score += 3
        return ai_score - human_score

    def minimax(self, board, depth, maximizing_player, game, ai_player):
        """
        Minimax algorithm with depth limit
        Returns: (evaluation_score, best_move)
        """
        valid_moves = game.get_valid_moves(board, ai_player if maximizing_player else (3 - ai_player))

        if depth == 0 or game.game_over(board) or not valid_moves:
            return self.evaluate_board(board, ai_player), None

        best_move = None
        
        if maximizing_player:  # AI's turn
            max_eval = -math.inf
            for move in valid_moves:
                new_board = copy.deepcopy(board)
                game.make_move(new_board, ai_player, move[0], move[1])
                eval, _ = self.minimax(new_board, depth - 1, False, game, ai_player)
                if eval > max_eval:
                    max_eval = eval
                    best_move = move
            return max_eval, best_move
            
        else:  # Human's turn (minimizing)
            min_eval = math.inf
            for move in valid_moves:
                new_board = copy.deepcopy(board)
                game.make_move(new_board, 3 - ai_player, move[0], move[1])
                eval, _ = self.minimax(new_board, depth - 1, True, game, ai_player)
                if eval < min_eval:
                    min_eval = eval
                    best_move = move
            return min_eval, best_move

    def get_best_move(self, game, board, ai_player):
        """Get the best move for the AI"""
        _, best_move = self.minimax(board, self.max_depth, True, game, ai_player)
        return best_move
