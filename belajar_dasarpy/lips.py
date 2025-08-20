import socket
from time import sleep
name_pc = socket.gethostname()

def welcome_message():
    modif = "*" * len(name_pc) 
    print(modif)
    print(f"{name_pc}")
    print(modif)

def exit():
    print("ok hitungan mundur dalam 3 detik")
    sleep(1)
    print('3...')
    sleep(1)
    print('2...')
    sleep(1)
    print('1...')
    sleep(1)
    print("ok bye bye bye")


if __name__ == "__main__":
    welcome_message()
    exit()