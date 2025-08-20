
import lips
def start():
    while True:
        print("selamat datang di warung kami")
        print("1. Menu")
        print("2. Pesan")
        print("3. Keluar")
        choice = input("Silakan pilih opsi: ")
        if choice == "1":
            print("Menampilkan menu...")
            menu = "1. item1\n", "2. item2\n", "3. item3"
            print(menu)
        elif choice == "2":
            print("Memproses pesanan...")
            menu = "1. item1\n", "2. item2\n", "3. item3"
            print(menu)
            order = input("Silakan masukkan pesanan Anda: ")
            if order == "1":
                print(f"Anda memesan {menu[0]}")
            elif order == "2":
                print(f"Anda memesan {menu[1]}")
            elif order == "3":
                print(f"Anda memesan {menu[2]}")
            else:
                print("Pesanan tidak valid.")
                while order not in ["1", "2", "3"]:
                    order = input("Silakan masukkan pesanan Anda: ")
        elif choice == "3":
            lanjut = input("Apakah Anda ingin melanjutkan? [lajut/stop]")
            if lanjut == "lajut":
                start()
            elif lanjut == "stop":
                awal.exit()
        else:
            print("Opsi tidak valid. Silakan coba lagi.")
            while choice not in ["1", "2", "3"]:
                choice = input("Silakan pilih opsi: ")
if __name__ == "__main__":
    start()