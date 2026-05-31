import tkinter as tk
from visualizer import DequeVisualizerUI

def main():
    root = tk.Tk()
    root.title("Deque / Stack / Queue Visualizer")
    root.geometry("1200x700")
    root.configure(bg="#1e1e1e")

    app = DequeVisualizerUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()