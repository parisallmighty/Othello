# ai.py
# AI opponent using Minimax with Alpha-Beta Pruning

import math
import copy
from constants import BOARD_SIZE, BLACK, WHITE, DIRECTIONS

# Position weights reflect strategic square values:
#   Corners (+4) are best — can never be flipped
#   X-squares (-4, diagonal to corners) are worst — gift the corner to opponent
#   Edges (+2) are stable and hard to flip
#   C-squares (-3, adjacent to corners on edges) are dangerous
POSITION_WEIGHTS = [
    [ 4, -3,  2,  2,  2,  2, -3,  4],
    [-3, -4, -1, -1, -1, -1, -4, -3],
    [ 2, -1,  1,  0,  0,  1, -1,  2],
    [ 2, -1,  0,  1,  1,  0, -1,  2],
    [ 2, -1,  0,  1,  1,  0, -1,  2],
    [ 2, -1,  1,  0,  0,  1, -1,  2],
    [-3, -4, -1, -1, -1, -1, -4, -3],
    [ 4, -3,  2,  2,  2,  2, -3,  4],
]


class OthelloAI:
    """AI using Minimax with Alpha-Beta Pruning and heuristic evaluation"""

    def __init__(self, max_depth=6):
        self.max_depth = max_depth

    def evaluate_board(self, board, game, ai_player):
        """
        Heuristic evaluation combining:
          - Positional weights (corner control, edge safety, dangerous squares)
          - Mobility difference (more moves = more control)
        Positive = good for AI, Negative = good for human.
        """
        human_player = 3 - ai_player
        positional_score = 0

        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if board[i][j] == ai_player:
                    positional_score += POSITION_WEIGHTS[i][j]
                elif board[i][j] == human_player:
                    positional_score -= POSITION_WEIGHTS[i][j]

        # Mobility: reward having more moves than opponent
        ai_moves = len(game.get_valid_moves(board, ai_player))
        human_moves = len(game.get_valid_moves(board, human_player))
        mobility_score = ai_moves - human_moves

        return positional_score + (2 * mobility_score)

    def minimax(self, board, depth, maximizing_player, game, ai_player, alpha, beta):
        """
        Minimax with Alpha-Beta Pruning.

        alpha: best score the maximizer (AI) can guarantee so far
        beta:  best score the minimizer (human) can guarantee so far

        When beta <= alpha, the current branch is pruned because the opponent
        would never allow us to reach this position — no need to explore further.

        Returns: (evaluation_score, best_move)
        """
        current_player = ai_player if maximizing_player else (3 - ai_player)
        valid_moves = game.get_valid_moves(board, current_player)

        # Base case: depth reached, game over, or no moves available
        if depth == 0 or game.game_over(board) or not valid_moves:
            return self.evaluate_board(board, game, ai_player), None

        # Order moves: check higher-weight positions first so pruning triggers sooner
        valid_moves.sort(key=lambda m: POSITION_WEIGHTS[m[0]][m[1]], reverse=maximizing_player)

        best_move = None

        if maximizing_player:  # AI's turn — maximize score
            max_eval = -math.inf
            for move in valid_moves:
                new_board = copy.deepcopy(board)
                game.make_move(new_board, ai_player, move[0], move[1])
                eval_score, _ = self.minimax(new_board, depth - 1, False, game, ai_player, alpha, beta)
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Beta cutoff — minimizer won't allow this path
            return max_eval, best_move

        else:  # Human's turn — minimize score
            min_eval = math.inf
            for move in valid_moves:
                new_board = copy.deepcopy(board)
                game.make_move(new_board, 3 - ai_player, move[0], move[1])
                eval_score, _ = self.minimax(new_board, depth - 1, True, game, ai_player, alpha, beta)
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break  # Alpha cutoff — maximizer won't allow this path
            return min_eval, best_move

    def get_best_move(self, game, board, ai_player):
        """Get the best move for the AI using minimax with alpha-beta"""
        _, best_move = self.minimax(
            board, self.max_depth, True, game, ai_player,
            alpha=-math.inf, beta=math.inf
        )
        return best_move