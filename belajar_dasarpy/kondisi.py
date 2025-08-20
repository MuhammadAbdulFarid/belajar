# == sama dengan 
# > lebih dari
# < kurang dari
# != tidak sama dengan
# >= lebih dari samadengan
# <= kurang dari sama dengan 
# elif / else is Menggunakan elif: Dengan menggunakan elif, seluruh blok if, elif, dan else dianggap sebagai satu kesatuan. Python akan mengecek kondisi dari atas ke bawah, dan begitu menemukan kondisi yang True, ia akan mengeksekusi blok kode tersebut dan langsung melompati sisa blok elif dan else. Ini memastikan hanya satu dari ketiga kategori usia yang akan dicetak.
usia = input("masukkan usia lu bro")
if int (usia) >= 20 and int (usia) <= 30:
    print("berarti lu ramaja bro!! ")
elif int (usia) > 30 :
    print("wah lu udah tua bro males gw!!!!!")
elif int (usia) < 20 :
    print("lu masih bocil cok")
else:
    print("wah berarti lu udh mati cok")