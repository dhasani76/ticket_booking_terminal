from models import User, Seat, Card

if __name__ == "__main__":
    name = input("Your full name: ")
    seat_id = input("Preferred Seat Number [A|B][1-9]: ")
    card_type = input("Your card type: ")
    card_number = input("Your card number: ")
    card_cvc = input("Your card CVC: ")
    card_holder = input("Cardholder name: ")

    user = User(name=name)
    seat = Seat(seat_id=seat_id)
    card = Card(card_type=card_type, number=card_number, cvc=card_cvc, holder=card_holder)

    print(user.buy_ticket(seat=seat, card=card))
