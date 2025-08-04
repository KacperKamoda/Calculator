import tkinter as tk
from tkinter import ttk, messagebox
import math
import json
import os
from typing import Optional, Union


class AdvancedCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Calculator")
        self.root.geometry("500x700")
        self.root.resizable(False, False)

        # Calculator state
        self.current_mode = "standard"
        self.current_number = "0"
        self.previous_number = None
        self.operation = None
        self.waiting_for_operand = False
        self.history = []
        self.memory = 0
        self.angle_mode = "rad"  # "rad" or "deg"
        self.base = 10  # 2, 8, 10, 16 for programmer mode

        # Load theme
        self.load_theme()

        # Create GUI
        self.create_widgets()
        self.setup_layout()

        # Bind keyboard events
        self.bind_keyboard_events()

    def load_theme(self):
        """Load theme from file or use default"""
        self.theme_file = "theme.json"
        if os.path.exists(self.theme_file):
            try:
                with open(self.theme_file, 'r') as f:
                    self.theme = json.load(f)
            except:
                self.theme = self.get_default_theme()
        else:
            self.theme = self.get_default_theme()

    def get_default_theme(self):
        """Get default light theme"""
        return {
            "bg": "#f8fafc",
            "fg": "#1e293b",
            "button_bg": "#ffffff",
            "button_fg": "#1e293b",
            "operator_bg": "#fef3c7",
            "operator_fg": "#92400e",
            "equals_bg": "#6366f1",
            "equals_fg": "#ffffff",
            "function_bg": "#e2e8f0",
            "function_fg": "#1e293b",
            "display_bg": "#ffffff",
            "display_fg": "#1e293b",
            "history_fg": "#64748b"
        }

    def save_theme(self):
        """Save current theme to file"""
        with open(self.theme_file, 'w') as f:
            json.dump(self.theme, f)

    def create_widgets(self):
        """Create all GUI widgets"""
        # Main frame
        self.main_frame = tk.Frame(self.root, bg=self.theme["bg"])

        # Header frame
        self.header_frame = tk.Frame(self.main_frame, bg=self.theme["bg"])

        # Mode switcher
        self.mode_var = tk.StringVar(value="standard")
        self.mode_frame = tk.Frame(self.header_frame, bg=self.theme["bg"])

        modes = [
            ("Standard", "standard"),
            ("Scientific", "scientific"),
            ("Programmer", "programmer")
        ]

        self.mode_buttons = {}
        for text, mode in modes:
            btn = tk.Button(
                self.mode_frame,
                text=text,
                command=lambda m=mode: self.switch_mode(m),
                bg=self.theme["button_bg"],
                fg=self.theme["button_fg"],
                relief="flat",
                padx=10,
                pady=5,
                font=("Arial", 10, "bold")
            )
            self.mode_buttons[mode] = btn
            btn.pack(side=tk.LEFT, padx=2)

        # Theme toggle
        self.theme_btn = tk.Button(
            self.header_frame,
            text="🌙",
            command=self.toggle_theme,
            bg=self.theme["button_bg"],
            fg=self.theme["button_fg"],
            relief="flat",
            width=3,
            font=("Arial", 12)
        )

        # Display frame
        self.display_frame = tk.Frame(self.main_frame, bg=self.theme["display_bg"])

        # History display
        self.history_var = tk.StringVar()
        self.history_label = tk.Label(
            self.display_frame,
            textvariable=self.history_var,
            bg=self.theme["display_bg"],
            fg=self.theme["history_fg"],
            font=("Arial", 10),
            anchor="e",
            justify="right"
        )

        # Main display
        self.display_var = tk.StringVar(value="0")
        self.display_label = tk.Label(
            self.display_frame,
            textvariable=self.display_var,
            bg=self.theme["display_bg"],
            fg=self.theme["display_fg"],
            font=("Arial", 24, "bold"),
            anchor="e",
            justify="right"
        )

        # Secondary display
        self.secondary_var = tk.StringVar()
        self.secondary_label = tk.Label(
            self.display_frame,
            textvariable=self.secondary_var,
            bg=self.theme["display_bg"],
            fg=self.theme["history_fg"],
            font=("Arial", 12),
            anchor="e",
            justify="right"
        )

        # Keypad frame
        self.keypad_frame = tk.Frame(self.main_frame, bg=self.theme["bg"])

        # Create keypad sections
        self.create_standard_keypad()
        self.create_scientific_keypad()
        self.create_programmer_keypad()

    def create_standard_keypad(self):
        """Create standard calculator keypad"""
        self.standard_frame = tk.Frame(self.keypad_frame, bg=self.theme["bg"])

        # Standard buttons layout
        standard_buttons = [
            [("C", "clear"), ("CE", "clear_entry"), ("⌫", "backspace"), ("÷", "÷")],
            [("7", "7"), ("8", "8"), ("9", "9"), ("×", "×")],
            [("4", "4"), ("5", "5"), ("6", "6"), ("−", "-")],
            [("1", "1"), ("2", "2"), ("3", "3"), ("+", "+")],
            [("0", "0"), (".", "."), ("±", "plus_minus"), ("=", "equals")]
        ]

        self.standard_buttons = {}
        for i, row in enumerate(standard_buttons):
            for j, (text, command) in enumerate(row):
                btn = self.create_button(self.standard_frame, text, command)
                btn.grid(row=i, column=j, padx=2, pady=2, sticky="nsew")
                self.standard_buttons[command] = btn

        # Configure grid weights
        for i in range(5):
            self.standard_frame.grid_rowconfigure(i, weight=1)
        for j in range(4):
            self.standard_frame.grid_columnconfigure(j, weight=1)

    def create_scientific_keypad(self):
        """Create scientific calculator keypad"""
        self.scientific_frame = tk.Frame(self.keypad_frame, bg=self.theme["bg"])

        # Scientific buttons layout
        scientific_buttons = [
            [("sin", "sin"), ("cos", "cos"), ("tan", "tan"), ("log", "log"), ("ln", "ln")],
            [("sin⁻¹", "asin"), ("cos⁻¹", "acos"), ("tan⁻¹", "atan"), ("√", "sqrt"), ("xʸ", "power")],
            [("x!", "factorial"), ("eˣ", "exp"), ("π", "pi"), ("e", "e"), ("|x|", "abs")],
            [("C", "clear"), ("CE", "clear_entry"), ("⌫", "backspace"), ("÷", "÷")],
            [("7", "7"), ("8", "8"), ("9", "9"), ("×", "×")],
            [("4", "4"), ("5", "5"), ("6", "6"), ("−", "-")],
            [("1", "1"), ("2", "2"), ("3", "3"), ("+", "+")],
            [("0", "0"), (".", "."), ("±", "plus_minus"), ("=", "equals")]
        ]

        self.scientific_buttons = {}
        for i, row in enumerate(scientific_buttons):
            for j, (text, command) in enumerate(row):
                btn = self.create_button(self.scientific_frame, text, command)
                btn.grid(row=i, column=j, padx=1, pady=1, sticky="nsew")
                self.scientific_buttons[command] = btn

        # Configure grid weights
        for i in range(8):
            self.scientific_frame.grid_rowconfigure(i, weight=1)
        for j in range(5):
            self.scientific_frame.grid_columnconfigure(j, weight=1)

    def create_programmer_keypad(self):
        """Create programmer calculator keypad"""
        self.programmer_frame = tk.Frame(self.keypad_frame, bg=self.theme["bg"])

        # Programmer buttons layout
        programmer_buttons = [
            [("HEX", "hex"), ("DEC", "dec"), ("OCT", "oct"), ("BIN", "bin")],
            [("AND", "and"), ("OR", "or"), ("XOR", "xor"), ("NOT", "not")],
            [("<<", "lsh"), (">>", "rsh"), ("MOD", "mod"), ("C", "clear")],
            [("7", "7"), ("8", "8"), ("9", "9"), ("÷", "÷")],
            [("4", "4"), ("5", "5"), ("6", "6"), ("×", "×")],
            [("1", "1"), ("2", "2"), ("3", "3"), ("−", "-")],
            [("0", "0"), ("A", "A"), ("F", "F"), ("+", "+")],
            [(".", "."), ("⌫", "backspace"), ("±", "plus_minus"), ("=", "equals")]
        ]

        self.programmer_buttons = {}
        for i, row in enumerate(programmer_buttons):
            for j, (text, command) in enumerate(row):
                btn = self.create_button(self.programmer_frame, text, command)
                btn.grid(row=i, column=j, padx=1, pady=1, sticky="nsew")
                self.programmer_buttons[command] = btn

        # Configure grid weights
        for i in range(8):
            self.programmer_frame.grid_rowconfigure(i, weight=1)
        for j in range(4):
            self.programmer_frame.grid_columnconfigure(j, weight=1)

    def create_button(self, parent, text, command):
        """Create a button with consistent styling"""
        # Determine button style
        if command in ["÷", "×", "−", "+", "="]:
            bg = self.theme["equals_bg"] if command == "=" else self.theme["operator_bg"]
            fg = self.theme["equals_fg"] if command == "=" else self.theme["operator_fg"]
        elif command in ["clear", "clear_entry", "backspace", "plus_minus"]:
            bg = self.theme["function_bg"]
            fg = self.theme["function_fg"]
        elif command in ["sin", "cos", "tan", "asin", "acos", "atan", "log", "ln",
                         "sqrt", "power", "factorial", "exp", "pi", "e", "abs",
                         "hex", "dec", "oct", "bin", "and", "or", "xor", "not", "lsh", "rsh", "mod"]:
            bg = self.theme["function_bg"]
            fg = self.theme["function_fg"]
        else:
            bg = self.theme["button_bg"]
            fg = self.theme["button_fg"]

        btn = tk.Button(
            parent,
            text=text,
            command=lambda: self.button_click(command),
            bg=bg,
            fg=fg,
            relief="flat",
            font=("Arial", 12, "bold"),
            width=6,
            height=2
        )

        # Bind hover effects
        btn.bind("<Enter>", lambda e: btn.config(bg=self.lighten_color(bg)))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))

        return btn

    def lighten_color(self, color):
        """Lighten a color for hover effects"""
        # Simple color lightening - you can implement more sophisticated color manipulation
        return color

    def setup_layout(self):
        """Setup the main layout"""
        # Pack main frame
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Header
        self.header_frame.pack(fill=tk.X, pady=(0, 10))
        self.mode_frame.pack(side=tk.LEFT)
        self.theme_btn.pack(side=tk.RIGHT)

        # Display
        self.display_frame.pack(fill=tk.X, pady=(0, 10))
        self.history_label.pack(fill=tk.X, padx=10, pady=(10, 5))
        self.display_label.pack(fill=tk.X, padx=10, pady=(0, 5))
        self.secondary_label.pack(fill=tk.X, padx=10, pady=(0, 10))

        # Keypad
        self.keypad_frame.pack(fill=tk.BOTH, expand=True)

        # Show standard mode by default
        self.show_mode("standard")

    def show_mode(self, mode):
        """Show the specified mode's keypad"""
        # Hide all keypads
        self.standard_frame.pack_forget()
        self.scientific_frame.pack_forget()
        self.programmer_frame.pack_forget()

        # Show selected keypad
        if mode == "standard":
            self.standard_frame.pack(fill=tk.BOTH, expand=True)
        elif mode == "scientific":
            self.scientific_frame.pack(fill=tk.BOTH, expand=True)
        elif mode == "programmer":
            self.programmer_frame.pack(fill=tk.BOTH, expand=True)

    def switch_mode(self, mode):
        """Switch calculator mode"""
        self.current_mode = mode
        self.mode_var.set(mode)

        # Update mode button styling
        for m, btn in self.mode_buttons.items():
            if m == mode:
                btn.config(bg=self.theme["equals_bg"], fg=self.theme["equals_fg"])
            else:
                btn.config(bg=self.theme["button_bg"], fg=self.theme["button_fg"])

        # Show appropriate keypad
        self.show_mode(mode)

        # Reset calculator state
        self.clear()

    def toggle_theme(self):
        """Toggle between light and dark themes"""
        if self.theme["bg"] == "#f8fafc":  # Light theme
            self.theme = {
                "bg": "#1e293b",
                "fg": "#f1f5f9",
                "button_bg": "#334155",
                "button_fg": "#f1f5f9",
                "operator_bg": "#fbbf24",
                "operator_fg": "#92400e",
                "equals_bg": "#8b5cf6",
                "equals_fg": "#ffffff",
                "function_bg": "#475569",
                "function_fg": "#f1f5f9",
                "display_bg": "#1e293b",
                "display_fg": "#f1f5f9",
                "history_fg": "#94a3b8"
            }
            self.theme_btn.config(text="☀️")
        else:  # Dark theme
            self.theme = self.get_default_theme()
            self.theme_btn.config(text="🌙")

        # Update all widgets
        self.update_theme()
        self.save_theme()

    def update_theme(self):
        """Update all widgets with new theme"""
        # Update main frame
        self.main_frame.config(bg=self.theme["bg"])
        self.header_frame.config(bg=self.theme["bg"])
        self.mode_frame.config(bg=self.theme["bg"])
        self.keypad_frame.config(bg=self.theme["bg"])

        # Update displays
        self.display_frame.config(bg=self.theme["display_bg"])
        self.history_label.config(bg=self.theme["display_bg"], fg=self.theme["history_fg"])
        self.display_label.config(bg=self.theme["display_bg"], fg=self.theme["display_fg"])
        self.secondary_label.config(bg=self.theme["display_bg"], fg=self.theme["history_fg"])

        # Update keypads
        self.standard_frame.config(bg=self.theme["bg"])
        self.scientific_frame.config(bg=self.theme["bg"])
        self.programmer_frame.config(bg=self.theme["bg"])

        # Update all buttons (simplified - you might want to implement a more comprehensive update)
        self.update_button_themes()

    def update_button_themes(self):
        """Update button themes"""
        # This is a simplified version - you would need to update each button individually
        pass

    def bind_keyboard_events(self):
        """Bind keyboard events"""
        self.root.bind("<Key>", self.keyboard_event)

    def keyboard_event(self, event):
        """Handle keyboard events"""
        key = event.char

        if key in "0123456789.":
            self.input_number(key)
        elif key in "+-*/":
            operator_map = {"*": "×", "/": "÷", "-": "−"}
            self.input_operator(operator_map.get(key, key))
        elif event.keysym == "Return":
            self.calculate()
        elif event.keysym == "BackSpace":
            self.backspace()
        elif event.keysym == "Escape":
            self.clear()

    def button_click(self, command):
        """Handle button clicks"""
        if command.isdigit() or command == ".":
            self.input_number(command)
        elif command in ["÷", "×", "−", "+", "="]:
            if command == "=":
                self.calculate()
            else:
                self.input_operator(command)
        else:
            self.perform_action(command)

    def input_number(self, num):
        """Input a number"""
        if self.waiting_for_operand:
            self.current_number = num
            self.waiting_for_operand = False
        else:
            if num == "." and "." in self.current_number:
                return
            if self.current_number == "0" and num != ".":
                self.current_number = num
            else:
                self.current_number += num

        self.update_display()

    def input_operator(self, operator):
        """Input an operator"""
        try:
            input_value = float(self.current_number)

            if self.previous_number is None and not math.isnan(input_value):
                self.previous_number = input_value
            elif self.operation:
                result = self.perform_calculation()
                self.current_number = str(result)
                self.previous_number = result

            self.waiting_for_operand = True
            self.operation = operator
            self.update_display()
        except ValueError:
            messagebox.showerror("Error", "Invalid number")

    def perform_action(self, action):
        """Perform calculator actions"""
        try:
            if action == "clear":
                self.clear()
            elif action == "clear_entry":
                self.clear_entry()
            elif action == "backspace":
                self.backspace()
            elif action == "plus_minus":
                self.toggle_sign()
            elif action in ["sin", "cos", "tan", "asin", "acos", "atan", "log", "ln",
                            "sqrt", "power", "factorial", "exp", "abs"]:
                self.scientific_function(action)
            elif action in ["pi", "e"]:
                self.input_constant(action)
            elif action in ["hex", "dec", "oct", "bin"]:
                self.change_base(action)
            elif action in ["and", "or", "xor", "not", "lsh", "rsh"]:
                self.bitwise_operation(action)
            elif action == "mod":
                self.input_operator("%")

            self.update_display()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear(self):
        """Clear calculator"""
        self.current_number = "0"
        self.previous_number = None
        self.operation = None
        self.waiting_for_operand = False
        self.history = []
        self.update_display()
        self.update_history()

    def clear_entry(self):
        """Clear current entry"""
        self.current_number = "0"
        self.waiting_for_operand = False

    def backspace(self):
        """Delete last character"""
        if len(self.current_number) > 1:
            self.current_number = self.current_number[:-1]
        else:
            self.current_number = "0"

    def toggle_sign(self):
        """Toggle number sign"""
        try:
            self.current_number = str(-float(self.current_number))
        except ValueError:
            pass

    def calculate(self):
        """Calculate result"""
        if self.operation and self.previous_number is not None:
            try:
                result = self.perform_calculation()
                self.add_to_history(f"{self.previous_number} {self.operation} {self.current_number} = {result}")
                self.current_number = str(result)
                self.previous_number = None
                self.operation = None
                self.waiting_for_operand = True
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def perform_calculation(self):
        """Perform the actual calculation"""
        current = float(self.current_number)
        previous = float(self.previous_number)

        if self.operation == "+":
            return previous + current
        elif self.operation == "−":
            return previous - current
        elif self.operation == "×":
            return previous * current
        elif self.operation == "÷":
            if current == 0:
                raise ValueError("Division by zero")
            return previous / current
        elif self.operation == "%":
            return previous % current
        else:
            return current

    def scientific_function(self, func):
        """Perform scientific functions"""
        value = float(self.current_number)
        result = None

        if func == "sin":
            result = math.sin(self.to_radians(value))
        elif func == "cos":
            result = math.cos(self.to_radians(value))
        elif func == "tan":
            result = math.tan(self.to_radians(value))
        elif func == "asin":
            result = self.from_radians(math.asin(value))
        elif func == "acos":
            result = self.from_radians(math.acos(value))
        elif func == "atan":
            result = self.from_radians(math.atan(value))
        elif func == "log":
            result = math.log10(value)
        elif func == "ln":
            result = math.log(value)
        elif func == "sqrt":
            result = math.sqrt(value)
        elif func == "power":
            self.previous_number = value
            self.operation = "^"
            self.waiting_for_operand = True
            return
        elif func == "factorial":
            result = self.factorial(value)
        elif func == "exp":
            result = math.exp(value)
        elif func == "abs":
            result = abs(value)

        if result is not None:
            self.add_to_history(f"{func}({value}) = {result}")
            self.current_number = str(result)
            self.waiting_for_operand = True

    def input_constant(self, constant):
        """Input mathematical constants"""
        if constant == "pi":
            self.current_number = str(math.pi)
        elif constant == "e":
            self.current_number = str(math.e)
        self.waiting_for_operand = True

    def change_base(self, new_base):
        """Change number base (programmer mode)"""
        base_map = {"hex": 16, "dec": 10, "oct": 8, "bin": 2}
        self.base = base_map[new_base]

        try:
            value = int(self.current_number, 10)
            if new_base == "hex":
                result = hex(value)[2:].upper()
            elif new_base == "oct":
                result = oct(value)[2:]
            elif new_base == "bin":
                result = bin(value)[2:]
            else:
                result = str(value)

            self.current_number = result
            self.waiting_for_operand = True
        except ValueError:
            messagebox.showerror("Error", "Invalid number for base conversion")

    def bitwise_operation(self, operation):
        """Perform bitwise operations"""
        try:
            value = int(self.current_number, self.base)

            if self.previous_number is not None and self.operation:
                prev = int(self.previous_number, self.base)

                if operation == "and":
                    result = prev & value
                elif operation == "or":
                    result = prev | value
                elif operation == "xor":
                    result = prev ^ value
                elif operation == "lsh":
                    result = prev << value
                elif operation == "rsh":
                    result = prev >> value

                self.current_number = str(result)
                self.previous_number = None
                self.operation = None
            elif operation == "not":
                result = ~value
                self.current_number = str(result)
            else:
                self.previous_number = value
                self.operation = operation
                self.waiting_for_operand = True
        except ValueError:
            messagebox.showerror("Error", "Invalid number for bitwise operation")

    def to_radians(self, degrees):
        """Convert degrees to radians if needed"""
        return degrees * math.pi / 180 if self.angle_mode == "deg" else degrees

    def from_radians(self, radians):
        """Convert radians to degrees if needed"""
        return radians * 180 / math.pi if self.angle_mode == "deg" else radians

    def factorial(self, n):
        """Calculate factorial"""
        if n < 0 or n != int(n):
            raise ValueError("Factorial only defined for non-negative integers")
        if n == 0 or n == 1:
            return 1
        return math.factorial(int(n))

    def add_to_history(self, entry):
        """Add entry to history"""
        self.history.append(entry)
        if len(self.history) > 5:
            self.history.pop(0)
        self.update_history()

    def update_history(self):
        """Update history display"""
        self.history_var.set(" | ".join(self.history))

    def update_display(self):
        """Update main display"""
        self.display_var.set(self.current_number)

        if self.operation and self.previous_number is not None:
            self.secondary_var.set(f"{self.previous_number} {self.operation}")
        else:
            self.secondary_var.set("")


def main():
    root = tk.Tk()
    app = AdvancedCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()