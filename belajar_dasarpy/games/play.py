import random
import awal
def start():
    while True:
        maskot = random.randint(1, 10)
        kotak = "|_|"
        kali = [kotak] * 10
        kosong = kali.copy()
        kali[maskot - 1] = "|0_0|"
        kosong = " ".join(kosong)
        kali = " ".join(kali)

        print(f'selamat datang di game ini {kosong}')


        pilih =input("dimana kotak yang ada isinya [1/2/3/4/5/6/7/8/9/10] dimana ka yang ada isinya :")

        if int (pilih) == maskot:
            print(f"{kali} \n selamat kamu win karnam maskot berada di nomor {int (maskot)}")
        else:
            print(f"{kali} \n cobalgi anda gagal kasian nangis dulu karna maskot di nomor {int (maskot)}")
        
            
        lanjut = input("do you want to play again [yes/no]")
        while lanjut != "yes" and lanjut != "no":
            lanjut = input("do you want to play again [yes/no]")
        if lanjut == "no":
            awal.option()


if __name__== "__main__":
    start()