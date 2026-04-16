class Kitap:
    def __init__(self, kitap_adi, yazar, yil):
        self.kitap_adi = kitap_adi
        self.yazar = yazar
        self.yil = yil
        self.musait = True

    def __str__(self):
        durum = "Müsait" if self.musait else "Ödünç Verildi"
        return f"{self.kitap_adi} - {self.yazar} ({self.yil}) [{durum}]"

    def __repr__(self):
        return self.__str__()

class Kullanici:
    def __init__(self, isim):
        self.isim = isim
        self.alinan_kitaplar = []

    def odunc_al(self, kitap_objesi):
        if kitap_objesi.musait:
            kitap_objesi.musait = False
            self.alinan_kitaplar.append(kitap_objesi)
            print(f" {kitap_objesi.kitap_adi} alındı.")
        else:
            print("Kitap müsait değil.")

class PremiumKullanici(Kullanici):
    def odunc_al(self, kitap_objesi):
        if len(self.alinan_kitaplar) >= 5:
            print(" Premium limit doldu.")
        else:
            super().odunc_al(kitap_objesi)

kutuphane = []
aktif_kullanici = PremiumKullanici("Gökçe")

def kitap_ekle(ad, yazar, yil):
    kutuphane.append(Kitap(ad, yazar, yil))
    print("Kitap sisteme eklendi.")

def listele():
    for k in kutuphane:
        print(k)

def musait_olanlar():
    sonuc = list(filter(lambda k: k.musait, kutuphane))
    print(sonuc)

def yeni_kitaplar(yil_siniri):
    sonuc = list(filter(lambda k: k.yil >= yil_siniri, kutuphane))
    print(sonuc)

def kitap_isimlerini_al():
    isimler = list(map(lambda k: k.kitap_adi, kutuphane))
    print(isimler)

def ana_menu():
    while True:
        print("\n--- KÜTÜPHANE YÖNETİM SİSTEMİ ---")
        print("1- Kitap Ekle")
        print("2- Kitapları Listele")
        print("3- Müsait Kitaplar ")
        print("4- 2000 Sonrası Kitaplar ")
        print("5- Sadece Kitap İsimleri ")
        print("6- Kitap Ödünç Al ")
        print("7- Çıkış")
        secim = input("Seçim: ")

        if secim == "1":
            ad = input("Kitap Adı: "); yazar = input("Yazar: "); yil = int(input("Yıl: "))
            kitap_ekle(ad, yazar, yil)
        elif secim == "2":
            listele()
        elif secim == "3":
            musait_olanlar()
        elif secim == "4":
            yeni_kitaplar(2000)
        elif secim == "5":
            kitap_isimlerini_al()
        elif secim == "6":
            aranan = input("Kitap adı: ")
            for k in kutuphane:
                if k.kitap_adi == aranan:
                    aktif_kullanici.odunc_al(k)
                    break
        elif secim == "7":
            break

if __name__ == "__main__":
    ana_menu()