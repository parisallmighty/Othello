# gui.py
# Graphical User Interface for Othello

import tkinter as tk
from tkinter import messagebox
from constants import BOARD_SIZE, BLACK, WHITE
from game import OthelloGame
from ai import OthelloAI

class OthelloGUI:
    """Tkinter GUI for Othello game"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Othello - Human vs AI (Minimax)")
        self.game = OthelloGame()
        self.ai = OthelloAI(max_depth=6)  # Depth 6 is good balance
        self.cell_size = 70
        
        # Create canvas for board
        self.canvas = tk.Canvas(root, 
                                width=BOARD_SIZE * self.cell_size, 
                                height=BOARD_SIZE * self.cell_size, 
                                bg="green")
        self.canvas.pack()
        
        # Status label
        self.status_label = tk.Label(root, text="Your turn (Black)", font=("Arial", 14))
        self.status_label.pack()
        
        # Bind mouse click event
        self.canvas.bind("<Button-1>", self.human_move)
        
        # Draw initial board
        self.draw_board()
        
        # If AI starts (unlikely, but handle anyway)
        if self.game.current_player == WHITE:
            self.ai_move()

    def draw_board(self):
        """Draw the entire board with all pieces"""
        self.canvas.delete("all")
        
        # Draw grid lines
        for i in range(BOARD_SIZE + 1):
            self.canvas.create_line(0, i * self.cell_size, 
                                   BOARD_SIZE * self.cell_size, i * self.cell_size, 
                                   fill="black")
            self.canvas.create_line(i * self.cell_size, 0, 
                                   i * self.cell_size, BOARD_SIZE * self.cell_size, 
                                   fill="black")
        
        # Draw pieces
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if self.game.board[i][j] == BLACK:
                    self.draw_circle(i, j, "black")
                elif self.game.board[i][j] == WHITE:
                    self.draw_circle(i, j, "white")

    def draw_circle(self, row, col, color):
        """Draw a single piece at given position"""
        x1 = col * self.cell_size
        y1 = row * self.cell_size
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size
        self.canvas.create_oval(x1 + 5, y1 + 5, x2 - 5, y2 - 5, 
                               fill=color, outline="gray")

    def human_move(self, event):
        """Handle human player's move"""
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
        """Handle AI's move"""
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
        """End the game and show winner"""
        winner = self.game.get_winner(self.game.board)
        if winner == BLACK:
            msg = "You win!"
        elif winner == WHITE:
            msg = "AI wins!"
        else:
            msg = "It's a tie!"
        messagebox.showinfo("Game Over", msg)
        self.root.quit()
