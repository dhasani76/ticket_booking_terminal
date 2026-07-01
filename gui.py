import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
import sys
import subprocess
from models import User, Seat, Card

class CinemaBookingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cinema Ticket Booking System")
        self.root.geometry("880x560")
        self.root.resizable(False, False)
        
        # State variables
        self.selected_seat = None
        self.selected_price = 0.0
        self.seat_buttons = {}
        
        # Apply Styling
        self.style_app()
        self.create_widgets()
        self.load_seat_map()

    def style_app(self):
        # Configure root window background
        self.root.configure(bg="#F4F6F7")
        
        # Set Up TTK Style theme
        style = ttk.Style()
        style.theme_use('clam')
        
        # Global Styles
        style.configure('TFrame', background='#F4F6F7')
        style.configure('TLabelframe', background='#FFFFFF', bordercolor='#BDC3C7', borderwidth=1)
        style.configure('TLabelframe.Label', background='#FFFFFF', font=("Segoe UI", 11, "bold"), foreground="#2C3E50")
        style.configure('TLabel', background='#FFFFFF', foreground="#34495E", font=("Segoe UI", 10))
        style.configure('Header.TLabel', background='#F4F6F7', foreground="#2C3E50", font=("Segoe UI", 18, "bold"))
        style.configure('TSeparator', background='#E5E7E9')
        
        # Styling Entry & Combobox
        style.configure('TEntry', fieldbackground='#F8F9F9', bordercolor='#BDC3C7')
        style.configure('TCombobox', fieldbackground='#F8F9F9', bordercolor='#BDC3C7')

    def create_widgets(self):
        # Main layout frame
        main_container = ttk.Frame(self.root, padding=25)
        main_container.pack(fill="both", expand=True)
        
        # Header Label
        header_lbl = ttk.Label(
            main_container, 
            text="🎬 Book Your Ticket", 
            style="Header.TLabel"
        )
        header_lbl.pack(anchor="w", pady=(0, 15))
        
        # Main body container split into Left and Right columns
        split_frame = ttk.Frame(main_container)
        split_frame.pack(fill="both", expand=True)
        
        # Left Panel (Interactive Seat Map)
        left_panel = ttk.LabelFrame(split_frame, text="   Select a Seat   ", padding=20)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Seat Grid inside Left Panel
        self.seat_grid_frame = ttk.Frame(left_panel)
        self.seat_grid_frame.pack(fill="both", expand=True, pady=10)
        # Background of the grid matching the panel card
        self.seat_grid_frame.configure(style="TFrame")
        
        # Legend at the bottom of Seat Map
        legend_frame = ttk.Frame(left_panel)
        legend_frame.pack(fill="x", side="bottom", pady=(10, 0))
        
        self.create_legend_item(legend_frame, "#2ECC71", "Available")
        self.create_legend_item(legend_frame, "#E74C3C", "Occupied")
        self.create_legend_item(legend_frame, "#3498DB", "Selected")
        
        # Right Panel (Checkout / Payment Form)
        right_panel = ttk.LabelFrame(split_frame, text="   Booking & Payment Details   ", padding=20)
        right_panel.pack(side="right", fill="both", padx=(10, 0))
        
        # Form Container
        form_frame = ttk.Frame(right_panel)
        form_frame.pack(fill="both", expand=True)
        form_frame.configure(style="TFrame")
        
        # Customer Full Name
        ttk.Label(form_frame, text="Your Full Name:").grid(row=0, column=0, sticky="w", pady=6)
        self.name_entry = ttk.Entry(form_frame, width=28, font=("Segoe UI", 10))
        self.name_entry.grid(row=0, column=1, sticky="w", pady=6, padx=8)
        
        # Selected Seat Display
        ttk.Label(form_frame, text="Selected Seat:").grid(row=1, column=0, sticky="w", pady=6)
        self.seat_info_lbl = ttk.Label(
            form_frame, 
            text="None (Select a seat)", 
            font=("Segoe UI", 10, "bold"), 
            foreground="#7F8C8D"
        )
        self.seat_info_lbl.grid(row=1, column=1, sticky="w", pady=6, padx=8)
        
        # Divider Line
        sep = ttk.Separator(form_frame, orient="horizontal")
        sep.grid(row=2, column=0, columnspan=2, sticky="ew", pady=15)
        
        # Card Type Selector
        ttk.Label(form_frame, text="Card Type:").grid(row=3, column=0, sticky="w", pady=6)
        self.card_type_combo = ttk.Combobox(
            form_frame, 
            values=["Visa", "Master Card"], 
            state="readonly", 
            width=26, 
            font=("Segoe UI", 10)
        )
        self.card_type_combo.set("Visa")
        self.card_type_combo.grid(row=3, column=1, sticky="w", pady=6, padx=8)
        
        # Card Number
        ttk.Label(form_frame, text="Card Number:").grid(row=4, column=0, sticky="w", pady=6)
        self.card_number_entry = ttk.Entry(form_frame, width=28, font=("Segoe UI", 10))
        self.card_number_entry.grid(row=4, column=1, sticky="w", pady=6, padx=8)
        
        # Card CVC
        ttk.Label(form_frame, text="Card CVC:").grid(row=5, column=0, sticky="w", pady=6)
        self.card_cvc_entry = ttk.Entry(form_frame, width=10, font=("Segoe UI", 10))
        self.card_cvc_entry.grid(row=5, column=1, sticky="w", pady=6, padx=8)
        
        # Cardholder Name
        ttk.Label(form_frame, text="Cardholder Name:").grid(row=6, column=0, sticky="w", pady=6)
        self.card_holder_entry = ttk.Entry(form_frame, width=28, font=("Segoe UI", 10))
        self.card_holder_entry.grid(row=6, column=1, sticky="w", pady=6, padx=8)
        
        # Confirmation Button
        self.book_btn = tk.Button(
            right_panel, 
            text="Confirm & Book Ticket", 
            bg="#2C3E50", 
            fg="white", 
            font=("Segoe UI", 11, "bold"), 
            relief="flat",
            activebackground="#1A252F",
            activeforeground="white",
            command=self.process_booking,
            cursor="hand2"
        )
        self.book_btn.pack(fill="x", side="bottom", pady=(15, 5))

    def create_legend_item(self, parent, color, text):
        frame = ttk.Frame(parent)
        frame.pack(side="left", padx=12)
        frame.configure(style="TFrame")
        
        lbl_color = tk.Label(frame, bg=color, width=2, height=1, relief="flat")
        lbl_color.pack(side="left")
        
        lbl_text = ttk.Label(frame, text=f" {text}", font=("Segoe UI", 9))
        lbl_text.pack(side="left")

    def load_seat_map(self):
        # Clear existing button widgets on redraw
        for btn in self.seat_buttons.values():
            btn[0].destroy()
        self.seat_buttons.clear()
        
        # Fetch status of all seats
        try:
            conn = sqlite3.connect("cinema.db")
            cursor = conn.cursor()
            cursor.execute("SELECT seat_id, taken, price FROM Seat")
            seats = cursor.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to fetch seat map:\n{e}")
            return
        
        # Sort seats logically by Row (letter) and Column (number)
        seats.sort(key=lambda x: (x[0][0], int(x[0][1:])))
        
        # Group by Row for grid alignment
        rows_data = {}
        for seat_id, taken, price in seats:
            row_letter = seat_id[0]
            if row_letter not in rows_data:
                rows_data[row_letter] = []
            rows_data[row_letter].append((seat_id, taken, price))
            
        # Draw seat grid layout
        grid_row = 0
        for row_letter in sorted(rows_data.keys()):
            # Row Identifier Label
            lbl_row = ttk.Label(
                self.seat_grid_frame, 
                text=f"Row {row_letter} ", 
                font=("Segoe UI", 11, "bold"), 
                foreground="#34495E"
            )
            lbl_row.grid(row=grid_row, column=0, sticky="w", padx=(5, 10), pady=8)
            
            col_idx = 1
            for seat_id, taken, price in rows_data[row_letter]:
                if taken:
                    bg_color = "#E74C3C"
                    cursor_style = "arrow"
                    # Bind double check showing warning
                    cmd = lambda s=seat_id: messagebox.showwarning("Occupied", f"Seat {s} is already taken!")
                else:
                    bg_color = "#2ECC71"
                    cursor_style = "hand2"
                    cmd = lambda s=seat_id, p=price: self.select_seat(s, p)
                
                # Render clean flat design buttons
                btn = tk.Button(
                    self.seat_grid_frame,
                    text=seat_id[1:],  # Show numeric coordinate for aesthetics
                    bg=bg_color,
                    fg="white",
                    font=("Segoe UI", 10, "bold"),
                    width=4,
                    height=2,
                    relief="flat",
                    cursor=cursor_style,
                    command=cmd
                )
                btn.grid(row=grid_row, column=col_idx, padx=4, pady=4)
                self.seat_buttons[seat_id] = (btn, taken, price)
                col_idx += 1
                
            grid_row += 1

    def select_seat(self, seat_id, price):
        # Revert previous selection color to green if it wasn't purchased
        if self.selected_seat and self.selected_seat in self.seat_buttons:
            prev_btn, taken, _ = self.seat_buttons[self.selected_seat]
            if not taken:
                prev_btn.configure(bg="#2ECC71")
                
        # Register new selection
        self.selected_seat = seat_id
        self.selected_price = price
        
        # Color selected seat as blue
        btn, _, _ = self.seat_buttons[seat_id]
        btn.configure(bg="#3498DB")
        
        # Update details pane label
        self.seat_info_lbl.configure(
            text=f"{seat_id}  (${price:.2f})", 
            foreground="#3498DB"
        )

    def process_booking(self):
        # Extract inputs
        name = self.name_entry.get().strip()
        card_type = self.card_type_combo.get()
        card_number = self.card_number_entry.get().strip()
        card_cvc = self.card_cvc_entry.get().strip()
        card_holder = self.card_holder_entry.get().strip()
        
        # Validations
        if not name:
            messagebox.showerror("Missing Information", "Please enter your name.")
            return
        if not self.selected_seat:
            messagebox.showerror("Missing Information", "Please select a seat from the map.")
            return
        if not card_number or not card_cvc or not card_holder:
            messagebox.showerror("Missing Information", "Please enter your card billing details.")
            return
            
        # Instantiate seat, card, and user objects from main.py
        user = User(name=name)
        seat = Seat(seat_id=self.selected_seat)
        card = Card(card_type=card_type, number=card_number, cvc=card_cvc, holder=card_holder)
        
        # Execute booking transaction
        result = user.buy_ticket(seat=seat, card=card)
        
        if result == "Purchase Completed Successfully.":
            messagebox.showinfo(
                "Purchase Successful", 
                f"Booking Confirmed!\n\nSeat Selected: {self.selected_seat}\nAmount Billed: ${self.selected_price:.2f}\n\nDigital ticket PDF generated successfully."
            )
            
            # Clear UI elements
            self.name_entry.delete(0, tk.END)
            self.card_number_entry.delete(0, tk.END)
            self.card_cvc_entry.delete(0, tk.END)
            self.card_holder_entry.delete(0, tk.END)
            self.selected_seat = None
            self.selected_price = 0.0
            self.seat_info_lbl.configure(text="None (Select a seat)", foreground="#7F8C8D")
            
            # Refresh seat map grid
            self.load_seat_map()
            
            # Prompt to open generated PDF ticket
            if os.path.exists("ticket.pdf"):
                if messagebox.askyesno("Open Ticket", "Would you like to view the digital ticket PDF now?"):
                    self.open_pdf("ticket.pdf")
        else:
            messagebox.showerror("Transaction Denied", result)

    def open_pdf(self, file_path):
        try:
            if sys.platform == "win32":
                os.startfile(file_path)
            elif sys.platform == "darwin":
                subprocess.run(["open", file_path])
            else:
                subprocess.run(["xdg-open", file_path])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open digital PDF:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = CinemaBookingApp(root)
    root.mainloop()
