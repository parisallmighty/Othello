# gui.py
import tkinter as tk
from tkinter import messagebox
from constants import BOARD_SIZE, BLACK, WHITE
from game import OthelloGame
from ai import OthelloAI

class OthelloGUI:
    """Graphical user interface for Othello game"""
    
    def __init__(self, root, ai_depth=6):
        self.root = root
        self.root.title("Othello - Human vs AI")
        self.root.resizable(False, False)
        
        # Game components
        self.game = OthelloGame()
        self.ai = OthelloAI(depth=ai_depth)
        
        # UI settings
        self.cell_size = 70
        self.colors = {
            'board': 'green',
            'grid': 'black',
            'black_piece': 'black',
            'white_piece': 'white',
            'outline': 'gray'
        }
        
        # Create UI elements
        self._create_widgets()
        self._draw_board()
        
        # Start game (Human goes first)
        self.status_label.config(text="Your turn (Black)")
    
    def _create_widgets(self):
        """Create all GUI widgets"""
        # Game board canvas
        board_size_px = BOARD_SIZE * self.cell_size
        self.canvas = tk.Canvas(
            self.root,
            width=board_size_px,
            height=board_size_px,
            bg=self.colors['board'],
            cursor="hand2"
        )
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self._on_human_move)
        
        # Info frame
        info_frame = tk.Frame(self.root)
        info_frame.pack(pady=5)
        
        # Status label
        self.status_label = tk.Label(
            info_frame,
            text="",
            font=("Arial", 14, "bold"),
            fg="blue"
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Score label
        self.score_label = tk.Label(
            info_frame,
            text="Black: 2 | White: 2",
            font=("Arial", 12)
        )
        self.score_label.pack(side=tk.RIGHT, padx=10)
        
        # Control buttons frame
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        self.new_game_btn = tk.Button(
            button_frame,
            text="New Game",
            command=self._reset_game,
            font=("Arial", 10),
            width=12
        )
        self.new_game_btn.pack(side=tk.LEFT, padx=5)
        
        self.pass_btn = tk.Button(
            button_frame,
            text="Pass Turn",
            command=self._pass_turn,
            font=("Arial", 10),
            width=12
        )
        self.pass_btn.pack(side=tk.LEFT, padx=5)
    
    def _draw_board(self):
        """Draw the entire board"""
        self.canvas.delete("all")
        
        # Draw grid lines
        for i in range(BOARD_SIZE + 1):
            self.canvas.create_line(
                0, i * self.cell_size,
                BOARD_SIZE * self.cell_size, i * self.cell_size,
                fill=self.colors['grid']
            )
            self.canvas.create_line(
                i * self.cell_size, 0,
                i * self.cell_size, BOARD_SIZE * self.cell_size,
                fill=self.colors['grid']
            )
        
        # Draw pieces
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.game.board[row][col]
                if piece != 0:
                    self._draw_piece(row, col, piece)
        
        # Update score display
        self._update_score()
    
    def _draw_piece(self, row, col, color):
        """Draw a single piece on the board"""
        x1 = col * self.cell_size
        y1 = row * self.cell_size
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size
        
        fill_color = self.colors['black_piece'] if color == BLACK else self.colors['white_piece']
        
        self.canvas.create_oval(
            x1 + 5, y1 + 5,
            x2 - 5, y2 - 5,
            fill=fill_color,
            outline=self.colors['outline'],
            width=2
        )
    
    def _update_score(self):
        """Update the score display"""
        black_score, white_score = self.game.get_score(self.game.board)
        self.score_label.config(text=f"Black: {black_score} | White: {white_score}")
    
    def _on_human_move(self, event):
        """Handle human player's move"""
        if self.game.current_player != BLACK:
            return
        
        col = event.x // self.cell_size
        row = event.y // self.cell_size
        
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            if self.game.is_valid_move(self.game.board, BLACK, row, col):
                self.game.make_move(self.game.board, BLACK, row, col)
                self._draw_board()
                
                if self.game.is_game_over(self.game.board):
                    self._end_game()
                    return
                
                # Switch to AI
                self.game.current_player = WHITE
                self.status_label.config(text="AI is thinking (White)...")
                self.root.update()
                
                # Schedule AI move (small delay for better UX)
                self.root.after(300, self._ai_move)
            else:
                messagebox.showwarning("Invalid Move", "You can't place a piece there!")
    
    def _ai_move(self):
        """Execute AI's move"""
        if self.game.current_player != WHITE:
            return
        
        # Check if AI has any valid moves
        if not self.game.has_valid_moves(self.game.board, WHITE):
            self.status_label.config(text="AI has no moves! Your turn.")
            self.game.current_player = BLACK
            
            # Check if game is over
            if self.game.is_game_over(self.game.board):
                self._end_game()
            return
        
        # Get AI move
        move = self.ai.get_best_move(self.game, self.game.board, WHITE)
        
        if move:
            self.game.make_move(self.game.board, WHITE, move[0], move[1])
            self._draw_board()
            
            if self.game.is_game_over(self.game.board):
                self._end_game()
                return
            
            # Switch back to human
            self.game.current_player = BLACK
            
            # Check if human has moves
            if not self.game.has_valid_moves(self.game.board, BLACK):
                self.status_label.config(text="You have no moves! AI's turn.")
                self.game.current_player = WHITE
                self.root.after(500, self._ai_move)
            else:
                self.status_label.config(text="Your turn (Black)")
        else:
            # AI has no valid moves
            self.game.current_player = BLACK
            self.status_label.config(text="AI passed! Your turn.")
            
            if self.game.is_game_over(self.game.board):
                self._end_game()
    
    def _pass_turn(self):
        """Manually pass the turn (for debugging or rare cases)"""
        if self.game.current_player == BLACK:
            if not self.game.has_valid_moves(self.game.board, BLACK):
                self.game.current_player = WHITE
                self.status_label.config(text="You passed! AI's turn.")
                self.root.after(500, self._ai_move)
            else:
                messagebox.showinfo("Cannot Pass", "You have valid moves available!")
    
    def _reset_game(self):
        """Reset the game to initial state"""
        self.game = OthelloGame()
        self._draw_board()
        self.status_label.config(text="Your turn (Black)")
    
    def _end_game(self):
        """Handle game over state"""
        winner = self.game.get_winner(self.game.board)
        black_score, white_score = self.game.get_score(self.game.board)
        
        if winner == BLACK:
            msg = f"🎉 You win! 🎉\nFinal score: Black {black_score} - White {white_score}"
        elif winner == WHITE:
            msg = f"🤖 AI wins! 🤖\nFinal score: White {white_score} - Black {black_score}"
        else:
            msg = f"🤝 It's a tie! 🤝\nFinal score: {black_score} - {white_score}"
        
        if messagebox.askyesno("Game Over", f"{msg}\n\nPlay again?"):
            self._reset_game()
        else:
            self.root.quit()
