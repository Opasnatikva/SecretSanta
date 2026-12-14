import copy
import json
import random
import smtplib
import ssl
import sys

from email.message import EmailMessage


def get_participants_from_json():
    couples = []
    all_participants = {}
    with open("emails.json", "r") as file:
        input_data = json.load(file)
        for email, name in input_data.items():
            if type(name) is dict:
                couples.append(name)
                for k, v in name.items():
                    all_participants[k] = v
            else:
                all_participants[email] = name
    couples = [[email for email in pair.keys()] for pair in couples]
    return couples, all_participants


def shuffle_participants(participants):
    return random.sample(participants, k=len(participants))


def check_couple_adjacency(participants, couple):
    index_one = participants.index(couple[0])
    index_two = participants.index(couple[1])
    if abs(index_one - index_two) == 1 or abs(index_two - index_one) == len(participants) - 1:
        return True
    return False


def send_email(secret_santa, giftee):
    message = EmailMessage()
    message["subject"] = "Secret Santa 2026"
    message["from"] = sys.argv[1]
    message["to"] = secret_santa
    message.set_content(f"""
    Здравей,
    
    Ти си таен Дядо Коледа на {giftee}!
    
    Поздрави,
    
    Дядо Коледа
    """)
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", context=context, port=465) as server:
        server.login(sys.argv[1], sys.argv[2])
        server.send_message(message)


def insert_mandatory_gifters(participants):
    gift_order = []
    with open("example_chains.json", "r") as file:
        chains = json.load(file)
    chain_continuations = []
    for value in chains.values():
        for element in value:
            chain_continuations.append(element)
    for member in participants:
        if member in chains.keys():
            gift_order.append(member)
            for element in chains[member]:
                gift_order.append(element)
        elif member not in chain_continuations:
            gift_order.append(member)
    return gift_order


def run_secret_santa():
    couples, participants = get_participants_from_json()
    all_participants = [email for email in participants.keys()]
    while True:
        adjacent_couple = False
        randomized_participants = shuffle_participants(all_participants)
        randomized_participants = insert_mandatory_gifters(randomized_participants)
        for couple in couples:
            if check_couple_adjacency(randomized_participants, couple):
                adjacent_couple = True
                break
        if not adjacent_couple:
            break

    for i in range(-1, len(randomized_participants) - 1):
        send_email(randomized_participants[i], participants[randomized_participants[i + 1]])


if __name__ == '__main__':
    run_secret_santa()
