saldo_awal = input("berapa saldo awal lu di atm lu")
deposit = input("berapa lu deposit")

saldo_akhir = int (saldo_awal) + int (deposit)

hutang = 50000

if saldo_akhir >= hutang:
    print("maka hutang lunas")
else:
    print("berarti saldo anda tidak cukup untuk membayar utang anda")