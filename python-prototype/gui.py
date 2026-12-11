# gui.py
# Graphical User Interface for Othello

import tkinter as tk
from tkinter import messagebox
import threading
from constants import BOARD_SIZE, BLACK, WHITE, EMPTY
from game import OthelloGame
from ai import OthelloAI


class OthelloGUI:
    """Tkinter GUI for Othello game"""

    def __init__(self, root):
        self.root = root
        self.root.title("Othello - Human vs AI (Minimax)")
        self.game = OthelloGame()
        self.ai = OthelloAI(max_depth=6)
        self.cell_size = 70
        self.ai_thinking = False  # Guard to block human clicks while AI thinks

        # Canvas for the board
        self.canvas = tk.Canvas(
            root,
            width=BOARD_SIZE * self.cell_size,
            height=BOARD_SIZE * self.cell_size,
            bg="#2d8a4e"  # Slightly nicer green
        )
        self.canvas.pack()

        # Score + status bar below the board
        info_frame = tk.Frame(root)
        info_frame.pack(fill=tk.X, padx=10, pady=4)

        self.score_label = tk.Label(info_frame, text="", font=("Arial", 12))
        self.score_label.pack(side=tk.LEFT)

        self.status_label = tk.Label(info_frame, text="Your turn (Black)", font=("Arial", 12, "bold"))
        self.status_label.pack(side=tk.RIGHT)

        self.canvas.bind("<Button-1>", self.human_move)

        self.draw_board()

        # Handle the unlikely case where AI goes first
        if self.game.current_player == WHITE:
            self.start_ai_move()

    # -------------------------------------------------------------------------
    # Drawing
    # -------------------------------------------------------------------------

    def draw_board(self):
        """Redraw the entire board"""
        self.canvas.delete("all")

        # Grid lines
        for i in range(BOARD_SIZE + 1):
            self.canvas.create_line(
                0, i * self.cell_size,
                BOARD_SIZE * self.cell_size, i * self.cell_size,
                fill="#1a5c33"
            )
            self.canvas.create_line(
                i * self.cell_size, 0,
                i * self.cell_size, BOARD_SIZE * self.cell_size,
                fill="#1a5c33"
            )

        # Highlight valid moves for human (only when it's their turn)
        if self.game.current_player == BLACK and not self.ai_thinking:
            for (r, c) in self.game.get_valid_moves(self.game.board, BLACK):
                x1 = c * self.cell_size + self.cell_size // 2 - 6
                y1 = r * self.cell_size + self.cell_size // 2 - 6
                x2 = x1 + 12
                y2 = y1 + 12
                self.canvas.create_oval(x1, y1, x2, y2, fill="#a8d5b5", outline="")

        # Pieces
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if self.game.board[i][j] == BLACK:
                    self.draw_circle(i, j, "black", "black")
                elif self.game.board[i][j] == WHITE:
                    self.draw_circle(i, j, "white", "white")

        # Update score display
        black_count = sum(row.count(BLACK) for row in self.game.board)
        white_count = sum(row.count(WHITE) for row in self.game.board)
        self.score_label.config(text=f"Black (You): {black_count}   White (AI): {white_count}")

    def draw_circle(self, row, col, fill_color, outline_color):
        """Draw a single disc"""
        pad = 5
        x1 = col * self.cell_size + pad
        y1 = row * self.cell_size + pad
        x2 = x1 + self.cell_size - pad * 2
        y2 = y1 + self.cell_size - pad * 2
        self.canvas.create_oval(x1, y1, x2, y2, fill=fill_color, outline=outline_color, width=2)

    # -------------------------------------------------------------------------
    # Human move
    # -------------------------------------------------------------------------

    def human_move(self, event):
        """Handle a click from the human player"""
        if self.game.current_player != BLACK or self.ai_thinking:
            return

        col = event.x // self.cell_size
        row = event.y // self.cell_size

        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            return

        if self.game.is_valid_move(self.game.board, BLACK, row, col):
            self.ai_thinking = True  # Block further clicks immediately
            self.game.make_move(self.game.board, BLACK, row, col)

            if self.game.game_over(self.game.board):
                self.draw_board()
                self.end_game()
                return

            self.game.current_player = WHITE
            self.status_label.config(text="AI thinking (White)...")
            self.draw_board()
            self.root.after(300, self.start_ai_move)
        else:
            messagebox.showwarning("Invalid move", "You can't play there!")

    # -------------------------------------------------------------------------
    # AI move — runs in a background thread so the UI stays responsive
    # -------------------------------------------------------------------------

    def start_ai_move(self):
        """Kick off the AI calculation in a background thread"""
        self.ai_thinking = True
        thread = threading.Thread(target=self.run_ai_move, daemon=True)
        thread.start()

    def run_ai_move(self):
        """Compute AI move (background thread) then schedule UI update"""
        move = self.ai.get_best_move(self.game, self.game.board, WHITE)
        # Schedule the UI update back on the main thread
        self.root.after(0, lambda: self.apply_ai_move(move))

    def apply_ai_move(self, move):
        """Apply the AI's chosen move and update the board (main thread)"""
        self.ai_thinking = False

        if move:
            self.game.make_move(self.game.board, WHITE, move[0], move[1])

            if self.game.game_over(self.game.board):
                self.draw_board()
                self.end_game()
                return

            # Check if black has any moves — if not, skip back to white
            if not self.game.get_valid_moves(self.game.board, BLACK):
                self.game.current_player = WHITE
                self.status_label.config(text="AI thinking (White)... — You have no moves, skipping")
                self.draw_board()
                self.root.after(800, self.start_ai_move)
            else:
                self.game.current_player = BLACK
                self.draw_board()
                self.status_label.config(text="Your turn (Black)")

        else:
            # AI has no valid moves — pass back to black
            if not self.game.get_valid_moves(self.game.board, BLACK):
                # Neither player has moves — game over
                self.draw_board()
                self.end_game()
                return

            self.game.current_player = BLACK
            self.draw_board()
            self.status_label.config(text="Your turn (Black) — AI passed")

    # -------------------------------------------------------------------------
    # End game
    # -------------------------------------------------------------------------

    def end_game(self):
        """Show the result and close"""
        winner = self.game.get_winner(self.game.board)
        black_count = sum(row.count(BLACK) for row in self.game.board)
        white_count = sum(row.count(WHITE) for row in self.game.board)
        score_line = f"Black: {black_count}  —  White: {white_count}"

        if winner == BLACK:
            msg = f"You win! 🎉\n{score_line}"
        elif winner == WHITE:
            msg = f"AI wins!\n{score_line}"
        else:
            msg = f"It's a tie!\n{score_line}"

        messagebox.showinfo("Game Over", msg)
        self.root.quit()