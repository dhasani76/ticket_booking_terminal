import random
import string
import sqlite3
from fpdf import FPDF

class User:
    """Represents a customer buying a ticket."""

    def __init__(self, name: str):
        self.name = name

    def buy_ticket(self, seat: 'Seat', card: 'Card') -> str:
        """
        Attempts to buy a seat ticket for the user.
        
        Args:
            seat (Seat): The seat to purchase.
            card (Card): The bank card used for the transaction.
            
        Returns:
            str: A message indicating the status of the booking.
        """
        if not seat.exists():
            return "Seat does not exist!"

        if seat.is_free():
            price = seat.get_price()
            if card.validate(price=price):
                seat.occupy()
                ticket = Ticket(user=self, price=price, seat_number=seat.seat_id)
                ticket.to_pdf()
                return "Purchase Completed Successfully."
            else:
                return "There was a problem with your card!"
        else:
            return "Seat is taken!"


class Seat:
    """Represents a physical Cinema Seat linked to a SQLite database."""
    database = 'cinema.db'

    def __init__(self, seat_id: str):
        self.seat_id = seat_id

    def exists(self) -> bool:
        """
        Checks if the seat coordinate exists in the database.
        
        Returns:
            bool: True if the seat exists, False otherwise.
        """
        connection = sqlite3.connect(self.database)
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT 1 FROM Seat WHERE seat_id = ?", [self.seat_id])
            row = cursor.fetchone()
            return row is not None
        finally:
            connection.close()

    def get_price(self) -> float:
        """
        Retrieves the price of the seat from the database.
        
        Returns:
            float: The seat price.
            
        Raises:
            ValueError: If the seat does not exist.
        """
        connection = sqlite3.connect(self.database)
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT price FROM Seat WHERE seat_id = ?", [self.seat_id])
            row = cursor.fetchone()
            if row is None:
                raise ValueError(f"Seat '{self.seat_id}' does not exist.")
            return float(row[0])
        finally:
            connection.close()

    def is_free(self) -> bool:
        """
        Checks if the seat is currently free (taken = 0).
        
        Returns:
            bool: True if free and exists, False otherwise.
        """
        connection = sqlite3.connect(self.database)
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT taken FROM Seat WHERE seat_id = ?", [self.seat_id])
            row = cursor.fetchone()
            if row is None:
                return False
            return row[0] == 0
        finally:
            connection.close()

    def occupy(self):
        """Marks the seat as taken (occupied) in the database."""
        if self.is_free():
            connection = sqlite3.connect(self.database)
            try:
                cursor = connection.cursor()
                cursor.execute("UPDATE Seat SET taken = ? WHERE seat_id = ?", [1, self.seat_id])
                connection.commit()
            finally:
                connection.close()


class Card:
    """Represents a banking Card used for validating transactions and checking balances."""
    database = 'banking.db'

    def __init__(self, card_type: str, number: str, cvc: str, holder: str):
        self.card_type = card_type
        self.number = number
        self.cvc = cvc
        self.holder = holder

    def validate(self, price: float) -> bool:
        """
        Checks if card credentials match database and if balance is sufficient.
        Deducts price and commits transaction updates.
        
        Args:
            price (float): Cost to charge to card.
            
        Returns:
            bool: True if card validation and transaction succeeded, False otherwise.
        """
        connection = sqlite3.connect(self.database)
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT balance FROM Card WHERE number = ? AND cvc = ?", 
                [self.number, self.cvc]
            )
            row = cursor.fetchone()
            if row:
                balance = row[0]
                if balance >= price:
                    cursor.execute(
                        "UPDATE Card SET balance = ? WHERE number = ? AND cvc = ?",
                        [balance - price, self.number, self.cvc]
                    )
                    connection.commit()
                    return True
            return False
        finally:
            connection.close()


class Ticket:
    """Represents a Digital Ticket receipt generated for the transaction."""

    def __init__(self, user: User, price: float, seat_number: str):
        self.user = user
        self.price = price
        self.seat_number = seat_number
        self.id = "".join([random.choice(string.ascii_letters) for _ in range(8)])

    def to_pdf(self):
        """Generates a ticket receipt PDF file."""
        pdf = FPDF(orientation='P', unit='pt', format='A4')
        pdf.add_page()

        # Ticket Header
        pdf.set_font(family='Times', style='B', size=24)
        pdf.cell(w=0, h=80, txt='Your Digital Ticket', border=1, ln=1, align='C')

        # Customer Name
        pdf.set_font(family='Times', style='B', size=14)
        pdf.cell(w=100, h=25, txt='Name: ', border=1)
        pdf.set_font(family='Times', style='', size=12)
        pdf.cell(w=0, h=25, txt=self.user.name, border=1, ln=1)
        pdf.cell(w=0, h=5, txt='', border=0, ln=1)

        # Ticket Receipt ID
        pdf.set_font(family='Times', style='B', size=14)
        pdf.cell(w=100, h=25, txt='Ticket No: ', border=1)
        pdf.set_font(family='Times', style='', size=12)
        pdf.cell(w=0, h=25, txt=self.id, border=1, ln=1)
        pdf.cell(w=0, h=5, txt='', border=0, ln=1)

        # Price Paid
        pdf.set_font(family='Times', style='B', size=14)
        pdf.cell(w=100, h=25, txt='Price: ', border=1)
        pdf.set_font(family='Times', style='', size=12)
        pdf.cell(w=0, h=25, txt=str(self.price), border=1, ln=1)
        pdf.cell(w=0, h=5, txt='', border=0, ln=1)

        # Seat Number Coordinate
        pdf.set_font(family='Times', style='B', size=14)
        pdf.cell(w=100, h=25, txt='Seat Number: ', border=1)
        pdf.set_font(family='Times', style='', size=12)
        pdf.cell(w=0, h=25, txt=self.seat_number, border=1, ln=1)
        pdf.cell(w=0, h=5, txt='', border=0, ln=1)

        pdf.output('ticket.pdf', 'F')
