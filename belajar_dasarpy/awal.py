
from lips import welcome_message,exit
from games import play
from tools import warung
def option():
    say_option = input("you cab choose the program:\n1.geame kotak-kotak \n2.warung mini \n3.exit \n\n")
    if say_option == "1":
        play.start()
    elif say_option == "2":
        warung.start()
    elif say_option == "3":
        back = input("do you want to go out [yes/no]")
        if back == "yes":
            exit()
    else:
        print("Invalid option. Please try again.")
        say_option = input("you cab choose the program:\n1.geame kotak-kotak \n2.warung mini \n3.exit \n\n")
        while say_option not in ["1", "2", "3"]:
            print("Invalid option. Please try again.")
            say_option = input("you cab choose the program:\n1.geame kotak-kotak \n2.warung mini \n3.exit \n\n")    
            exit()
def main():
    welcome_message()
    option()

if __name__ == "__main__":
    main()
