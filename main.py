import tkinter as tk
from tkinter import messagebox
import math
import copy

# -------------------------------
# Game constants
# -------------------------------
BOARD_SIZE = 8
EMPTY = 0
BLACK = 1  # Human (Black, goes first)
WHITE = 2  # AI (White)

DIRECTIONS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


# ----------------------------------------------------------------------------------------------------------------------
#                                                  Game logic
# ----------------------------------------------------------------------------------------------------------------------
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


# ----------------------------------------------------------------------------------------------------------------------
#                                   AI – Minimax with depth limit and heuristic
# ----------------------------------------------------------------------------------------------------------------------
class OthelloAI:
    def __init__(self, max_depth=6):
        self.max_depth = max_depth

    def evaluate_board(self, board, ai_player):
        # Simple heuristic: material difference + corner control
        ai_score = 0
        human_score = 0
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if board[i][j] == ai_player:
                    ai_score += 1
                    # Extra weight for corners
                    if (i, j) in [(0, 0), (0, 7), (7, 0), (7, 7)]:
                        ai_score += 3
                elif board[i][j] == (3 - ai_player):
                    human_score += 1
                    if (i, j) in [(0, 0), (0, 7), (7, 0), (7, 7)]:
                        human_score += 3
        return ai_score - human_score

    def minimax(self, board, depth, maximizing_player, game, ai_player):
        valid_moves = game.get_valid_moves(board, ai_player if maximizing_player else (3 - ai_player))

        if depth == 0 or game.game_over(board) or not valid_moves:
            return self.evaluate_board(board, ai_player), None

        best_move = None
        if maximizing_player:
            max_eval = -math.inf
            for move in valid_moves:
                new_board = copy.deepcopy(board)
                game.make_move(new_board, ai_player, move[0], move[1])
                eval, _ = self.minimax(new_board, depth - 1, False, game, ai_player)
                if eval > max_eval:
                    max_eval = eval
                    best_move = move
            return max_eval, best_move
        else:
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
        _, best_move = self.minimax(board, self.max_depth, True, game, ai_player)
        return best_move


# ----------------------------------------------------------------------------------------------------------------------
#                                               GUI using tkinter
# ----------------------------------------------------------------------------------------------------------------------
class OthelloGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Othello - Human vs AI (Minimax)")
        self.game = OthelloGame()
        self.ai = OthelloAI(max_depth=6)  # Depth 6 is good balance
        self.cell_size = 70
        self.canvas = tk.Canvas(root, width=BOARD_SIZE * self.cell_size, height=BOARD_SIZE * self.cell_size, bg="green")
        self.canvas.pack()
        self.status_label = tk.Label(root, text="Your turn (Black)", font=("Arial", 14))
        self.status_label.pack()
        self.canvas.bind("<Button-1>", self.human_move)
        self.draw_board()
        # If AI starts? No, human starts as BLACK.
        if self.game.current_player == WHITE:
            self.ai_move()

    def draw_board(self):
        self.canvas.delete("all")
        # Draw grid
        for i in range(BOARD_SIZE + 1):
            self.canvas.create_line(0, i * self.cell_size, BOARD_SIZE * self.cell_size, i * self.cell_size, fill="black")
            self.canvas.create_line(i * self.cell_size, 0, i * self.cell_size, BOARD_SIZE * self.cell_size, fill="black")
        # Draw pieces
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if self.game.board[i][j] == BLACK:
                    self.draw_circle(i, j, "black")
                elif self.game.board[i][j] == WHITE:
                    self.draw_circle(i, j, "white")

    def draw_circle(self, row, col, color):
        x1 = col * self.cell_size
        y1 = row * self.cell_size
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size
        self.canvas.create_oval(x1 + 5, y1 + 5, x2 - 5, y2 - 5, fill=color, outline="gray")

    def human_move(self, event):
        if self.game.current_player != BLACK:
            return
        col = event.x // self.cell_size
        row = event.y // self.cell_size
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            if self.game.is_valid_move(self.game.board, BLACK, row, col):
                self.game.make_move(self.game.board, BLACK, row, col)
                self.draw_board()
                if self.game.game_over(self.game.board):
                    self.end_game()
                    return
                self.game.current_player = WHITE
                self.status_label.config(text="AI thinking (White)...")
                self.root.update()
                self.root.after(500, self.ai_move)
            else:
                messagebox.showwarning("Invalid move", "You can't play there!")

    def ai_move(self):
        if self.game.current_player != WHITE:
            return
        move = self.ai.get_best_move(self.game, self.game.board, WHITE)
        if move:
            self.game.make_move(self.game.board, WHITE, move[0], move[1])
            self.draw_board()
            if self.game.game_over(self.game.board):
                self.end_game()
                return
            self.game.current_player = BLACK
            self.status_label.config(text="Your turn (Black)")
        else:
            # AI has no moves, switch back to human
            self.game.current_player = BLACK
            self.status_label.config(text="Your turn (Black) - AI passed")
            if self.game.game_over(self.game.board):
                self.end_game()

    def end_game(self):
        winner = self.game.get_winner(self.game.board)
        if winner == BLACK:
            msg = "You win!"
        elif winner == WHITE:
            msg = "AI wins!"
        else:
            msg = "It's a tie!"
        messagebox.showinfo("Game Over", msg)
        self.root.quit()


# ----------------------------------------------------------------------------------------------------------------------
#                                                      Main
# ----------------------------------------------------------------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    gui = OthelloGUI(root)
    root.mainloop()