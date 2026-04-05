# main.py
import sys
import tkinter as tk
from gui import OthelloGUI

def main():
    """Main entry point for the Othello game"""
    try:
        root = tk.Tk()

        AI_DIFFICULTY = 6  # 4=easy, 6=medium, 8=hard (the more the number the longer it takes for the AI to compute its move)
        
        game_gui = OthelloGUI(root, ai_depth=AI_DIFFICULTY)
        root.mainloop()
        
    except KeyboardInterrupt:
        print("\nGame closed by user")
        sys.exit(0)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
