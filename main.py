# main.py
# Main entry point for Othello game

import tkinter as tk
from gui import OthelloGUI


def main():
    """Initialize and run the game"""
    root = tk.Tk()
    gui = OthelloGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
