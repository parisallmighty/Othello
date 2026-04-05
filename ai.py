# ai.py
import math
import copy
from constants import BOARD_SIZE, EMPTY, BLACK, WHITE, AI_DEPTH

class OthelloAI:
    """AI opponent using Minimax algorithm with heuristic evaluation"""
    
    def __init__(self, depth=AI_DEPTH):
        self.max_depth = depth
    
    def evaluate_board(self, board, ai_player):
        """
        Heuristic evaluation function
        Positive = good for AI, Negative = good for Human
        """
        ai_score = 0
        human_score = 0
        
        # Corner positions (extremely valuable)
        corners = [(0,0), (0,7), (7,0), (7,7)]
        corner_weight = 5
        
        # Edge positions (semi-valuable)
        edge_weight = 2
        
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if board[i][j] == ai_player:
                    ai_score += 1
                    # Bonus for corners
                    if (i, j) in corners:
                        ai_score += corner_weight
                    # Small bonus for edges
                    elif i == 0 or i == 7 or j == 0 or j == 7:
                        ai_score += edge_weight
                
                elif board[i][j] == (3 - ai_player):
                    human_score += 1
                    if (i, j) in corners:
                        human_score += corner_weight
                    elif i == 0 or i == 7 or j == 0 or j == 7:
                        human_score += edge_weight
        
        return ai_score - human_score
    
    def minimax(self, board, depth, maximizing_player, game, ai_player):
        """
        Minimax algorithm with depth limit
        Returns: (evaluation, best_move)
        """
        current_player = ai_player if maximizing_player else (3 - ai_player)
        valid_moves = game.get_valid_moves(board, current_player)
        
        # Terminal conditions
        if depth == 0 or game.is_game_over(board) or not valid_moves:
            return self.evaluate_board(board, ai_player), None
        
        best_move = None
        
        if maximizing_player:  # AI's turn
            max_eval = -math.inf
            for move in valid_moves:
                new_board = copy.deepcopy(board)
                game.make_move(new_board, ai_player, move[0], move[1])
                eval_score, _ = self.minimax(new_board, depth - 1, False, game, ai_player)
                
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move
            
            return max_eval, best_move
        
        else:  # Human's turn (minimizing)
            min_eval = math.inf
            human_player = 3 - ai_player
            for move in valid_moves:
                new_board = copy.deepcopy(board)
                game.make_move(new_board, human_player, move[0], move[1])
                eval_score, _ = self.minimax(new_board, depth - 1, True, game, ai_player)
                
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move
            
            return min_eval, best_move
    
    def get_best_move(self, game, board, ai_player):
        """Get the best move for the AI using minimax"""
        _, best_move = self.minimax(board, self.max_depth, True, game, ai_player)
        return best_move
    
    def get_move_with_timeout(self, game, board, ai_player, timeout_seconds=5):
        """Get best move with timeout (for very deep searches)"""
        import threading
        
        result = [None]
        
        def target():
            result[0] = self.get_best_move(game, board, ai_player)
        
        thread = threading.Thread(target=target)
        thread.start()
        thread.join(timeout_seconds)
        
        if thread.is_alive():
            print("AI move calculation timed out, returning first valid move")
            valid_moves = game.get_valid_moves(board, ai_player)
            return valid_moves[0] if valid_moves else None
        
        return result[0]
