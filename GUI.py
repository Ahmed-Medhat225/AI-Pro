import time
import tkinter as tk
from tkinter import ttk, messagebox

# ==================================================
# 1. Backtracking Algorithm (Crossword Logic)
# ==================================================
class CrosswordGenerator:
    def __init__(self, size=20):
        self.size = size
        self.grid = [['-' for _ in range(size)] for _ in range(size)]
        self.words = []

    def set_words(self, words):
        self.words = sorted(words, key=len, reverse=True)

    def print_grid(self):
        for row in self.grid:
            print(" ".join(row))
        print("\n")

    def can_place(self, word, row, col, direction):
        if direction == 'H':
            if col + len(word) > self.size: return False
            for i in range(len(word)):
                current_char = self.grid[row][col + i]
                if current_char != '-' and current_char != word[i]:
                    return False
                if current_char == '-':
                    if row > 0 and self.grid[row-1][col+i] != '-': return False
                    if row < self.size-1 and self.grid[row+1][col+i] != '-': return False
            if col > 0 and self.grid[row][col-1] != '-': return False
            if col + len(word) < self.size and self.grid[row][col+len(word)] != '-': return False

        elif direction == 'V':
            if row + len(word) > self.size: return False
            for i in range(len(word)):
                current_char = self.grid[row + i][col]
                if current_char != '-' and current_char != word[i]:
                    return False
                if current_char == '-':
                    if col > 0 and self.grid[row+i][col-1] != '-': return False
                    if col < self.size-1 and self.grid[row+i][col+1] != '-': return False
            if row > 0 and self.grid[row-1][col] != '-': return False
            if row + len(word) < self.size and self.grid[row+len(word)][col] != '-': return False

        return True

    def get_intersections(self, word):
        is_empty = all(cell == '-' for row in self.grid for cell in row)
        if is_empty:
            mid_row = self.size // 2
            mid_col = max(0, (self.size - len(word)) // 2)
            return [(mid_row, mid_col, 'H')]

        positions = []
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != '-':
                    char_in_grid = self.grid[r][c]
                    for i, char_in_word in enumerate(word):
                        if char_in_word == char_in_grid:
                            start_col_h = c - i
                            if start_col_h >= 0 and self.can_place(word, r, start_col_h, 'H'):
                                positions.append((r, start_col_h, 'H'))
                            
                            start_row_v = r - i
                            if start_row_v >= 0 and self.can_place(word, start_row_v, c, 'V'):
                                positions.append((start_row_v, c, 'V'))
        return positions

    def place_word(self, word, row, col, direction):
        backup = {}
        if direction == 'H':
            for i in range(len(word)):
                backup[(row, col + i)] = self.grid[row][col + i]
                self.grid[row][col + i] = word[i]
        elif direction == 'V':
            for i in range(len(word)):
                backup[(row + i, col)] = self.grid[row + i][col]
                self.grid[row + i][col] = word[i]
        return backup

    def remove_word(self, backup):
        for (r, c), char in backup.items():
            self.grid[r][c] = char

    def solve(self, index=0):
        if index == len(self.words): return True
        word = self.words[index]
        possible_positions = self.get_intersections(word)

        for r, c, d in possible_positions:
            backup = self.place_word(word, r, c, d)
            if self.solve(index + 1): return True
            self.remove_word(backup)
        return False

# ==================================================
# 2. GUI Implementation (Tkinter)
# ==================================================
class CrosswordApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Backtracking Crossword Generator")
        self.geometry("900x700")
        self.configure(padx=10, pady=10)
        
        # Set theme
        style = ttk.Style(self)
        try:
            style.theme_use('clam')
        except:
            pass

        self.cg = None
        self.create_widgets()

    def create_widgets(self):
        # --- Left Panel (Controls) ---
        left_panel = ttk.Frame(self, width=250)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
        lbl_title = ttk.Label(left_panel, text="Crossword Rules Setup:", font=("Arial", 12, "bold"))
        lbl_title.pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(left_panel, text="Enter Words (separated by comma):", font=("Arial", 10)).pack(anchor=tk.W)
        
        self.words_text = tk.Text(left_panel, height=8, width=25, font=("Consolas", 10))
        default_words = "Ahmed,\nMohamed,\nSamir,\nSarah,\nMansoura,\nUniversity,\nComputer"
        self.words_text.insert("1.0", default_words)
        self.words_text.pack(pady=5)
        
        self.btn_generate = ttk.Button(left_panel, text="Generate Puzzle", command=self.generate)
        self.btn_generate.pack(pady=15, fill=tk.X)
        
        self.lbl_status = ttk.Label(left_panel, text="", font=("Arial", 10, "bold"))
        self.lbl_status.pack(pady=5)

        # --- Right Panel (Grid Display) ---
        self.right_panel = ttk.Frame(self, relief=tk.SUNKEN, borderwidth=2)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

    def generate(self):
        # 1. Parse Input
        words_input = self.words_text.get("1.0", tk.END).strip()
        # Remove spaces, handle commas/newlines
        words_input = words_input.replace('\n', ',').replace(' ', '')
        words = [w.strip().upper() for w in words_input.split(',') if w.strip()]
        
        if not words:
            messagebox.showwarning("Error", "Please enter at least one word!")
            return
            
        # 2. Update UI State
        self.lbl_status.config(text="Generating...\nPlease wait...", foreground="orange")
        self.update() # Force UI refresh
        
        # 3. Create Generator and Solve
        self.cg = CrosswordGenerator(size=25)  # Make grid slightly larger to fit words better
        self.cg.set_words(words)
        
        start_time = time.time()
        success = self.cg.solve()
        time_taken = time.time() - start_time
        
        # 4. Display Results
        if success:
            self.lbl_status.config(text=f"Success!\nTime: {time_taken:.3f} seconds.", foreground="green")
            self.draw_grid()
        else:
            self.lbl_status.config(text="Failed to fit words.\nTry removing words or\nusing more shared letters.", foreground="red")
            self.draw_grid() # Still draw what was placed

    def draw_grid(self):
        # Clear Right Panel
        for widget in self.right_panel.winfo_children():
            widget.destroy()
            
        if not self.cg: return

        # Find the bounding box to center the crossword
        min_r, max_r, min_c, max_c = self.cg.size, 0, self.cg.size, 0
        has_content = False
        
        for r in range(self.cg.size):
            for c in range(self.cg.size):
                if self.cg.grid[r][c] != '-':
                    has_content = True
                    min_r = min(min_r, r)
                    max_r = max(max_r, r)
                    min_c = min(min_c, c)
                    max_c = max(max_c, c)
                    
        # Fallback if grid is empty
        if not has_content:
            min_r, max_r, min_c, max_c = 0, self.cg.size-1, 0, self.cg.size-1

        grid_frame = ttk.Frame(self.right_panel)
        grid_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Draw Cells
        for r in range(min_r, max_r + 1):
            for c in range(min_c, max_c + 1):
                char = self.cg.grid[r][c]
                if char != '-':
                    # Filled Cell - White with black text and border
                    lbl = tk.Label(grid_frame, text=char, width=3, height=1,
                                   font=("Arial", 14, "bold"),
                                   bg="white", fg="black",
                                   relief="solid", borderwidth=1)
                else:
                    # Empty Background Cell - matches app background
                    lbl = tk.Label(grid_frame, text=" ", width=3, height=1)
                    
                lbl.grid(row=r-min_r, column=c-min_c, padx=0, pady=0)

if __name__ == "__main__":
    app = CrosswordApp()
    app.mainloop()
