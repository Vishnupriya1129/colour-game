import tkinter as tk
from ui import ColorGameUI

def main():
    root = tk.Tk()
    app = ColorGameUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()