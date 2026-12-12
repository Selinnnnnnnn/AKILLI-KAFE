"""Akıllı Kafe — terminalde sipariş ve gün sonu takibi."""
MENU = {
    "1": ("Latte", 90),
    "2": ("Çay", 30),
    "3": ("Brownie", 80),
    "4": ("Türk kahvesi", 65),
    "5": ("Limonata", 55),
}


def para(kurus):
    return f"{kurus // 100},{kurus % 100:02d} TL"


def secim_al(soru, secenekler):
    while True:
        cevap = input(soru).strip().lower()
        if cevap in secenekler:
            return cevap
        print("Geçerli seçenekler:", ", ".join(secenekler))


def adet_al(en_az):
    while True:
        try:
            adet = int(input(f"Adet (en az {en_az}): "))
            if adet >= en_az:
                return adet
        except ValueError:
            pass
        print(f"{en_az} veya daha büyük bir tam sayı gir.")


def saat_al():
    while True:
        metin = input("Sipariş saati (ör. 15 veya 15:30): ").strip()
        parcalar = metin.split(":")
        saat = parcalar[0]
        dakika = "00"
        if len(parcalar) == 2:
            dakika = parcalar[1]
        saat_gecerli = saat.isdecimal() and len(saat) <= 2 and int(saat) < 24
        dakika_gecerli = dakika.isdecimal() and len(dakika) == 2 and int(dakika) < 60
        if len(parcalar) <= 2 and saat_gecerli and dakika_gecerli:
            return int(saat) * 60 + int(dakika)
        print("00:00 ile 23:59 arasında geçerli bir saat gir.")


def sepeti_yaz(sepet):
    if not sepet:
        print("Sepet boş.")
        return
    print(f"{'No':<4}{'Ürün':<16}{'Adet':>5}{'Birim':>13}{'Tutar':>14}")
    for kod, adet in sepet.items():
        ad, fiyat = MENU[kod]
        birim = para(fiyat * 100)
        tutar = para(adet * fiyat * 100)
        print(f"{kod:<4}{ad:<16}{adet:>5}{birim:>13}{tutar:>14}")


def urun_ekle(sepet):
    for kod, (ad, fiyat) in MENU.items():
        print(f"{kod}. {ad} — {fiyat} TL")
    kod = secim_al("Ürün no: ", MENU)
    adet = adet_al(1)
    if kod in sepet:
        sepet[kod] += adet
    else:
        sepet[kod] = adet
    ad, fiyat = MENU[kod]
    print(f"Sepette {sepet[kod]} adet {ad} var.")


def adet_degistir(sepet):
    sepeti_yaz(sepet)
    if not sepet:
        return
    kod = secim_al("Düzenlenecek ürün no: ", sepet)
    print("Yeni adedi gir. Ürünü çıkarmak için 0 yaz.")
    adet = adet_al(0)
    if adet == 0:
        del sepet[kod]
    else:
        sepet[kod] = adet


def sepet_hazirla():
    sepet = {}
    while True:
        print("\n1. Ürün ekle   2. Sepeti gör   3. Adet değiştir / çıkar")
        print("4. Siparişi tamamla   0. Siparişi iptal et")
        secim = secim_al("Seçim: ", ("1", "2", "3", "4", "0"))
        if secim == "0":
            print("Sipariş iptal edildi.")
            return {}
        if secim == "1":
            urun_ekle(sepet)
        elif secim == "2":
            sepeti_yaz(sepet)
        elif secim == "3":
            adet_degistir(sepet)
        elif secim == "4":
            if sepet:
                return sepet
            print("Siparişi tamamlamak için önce ürün ekle.")


def indirim_bul(uye, dakika):
    mutlu_saat = 14 * 60 <= dakika < 17 * 60
    if uye and mutlu_saat:
        return 25, "Üyelik + Mutlu Saatler"
    if mutlu_saat:
        return 15, "Mutlu Saatler"
    if uye:
        return 10, "Üyelik"
    return 0, "İndirim yok"


def siparis_al():
    sepet = sepet_hazirla()
    if not sepet:
        return None
    isim = input("Müşteri adı: ").strip()
    while not isim:
        isim = input("Müşteri adını gir: ").strip()
    uye = secim_al("Kulüp üyesi mi? (E/H): ", ("e", "evet", "h", "hayır", "hayir"))
    dakika = saat_al()
    oran, neden = indirim_bul(uye in ("e", "evet"), dakika)
    ara_toplam = 0
    for kod, adet in sepet.items():
        fiyat_tl = MENU[kod][1]
        ara_toplam += fiyat_tl * 100 * adet
    indirim = ara_toplam * oran // 100
    odenecek = ara_toplam - indirim

    print("\n" + " KAFE FİŞİ ".center(52, "="))
    print(f"Müşteri: {isim}    Saat: {dakika // 60:02d}:{dakika % 60:02d}")
    sepeti_yaz(sepet)
    print("Ara toplam:", para(ara_toplam))
    if oran:
        print(f"{neden} (%{oran}): -{para(indirim)}")
    else:
        print(neden)
    print("Ödenecek:", para(odenecek))
    return sepet, odenecek


def gun_sonu_yaz(siparis_sayisi, tahsilat, satislar):
    print("\nGÜN SONU")
    print("Tamamlanan sipariş:", siparis_sayisi)
    print("Toplam tahsilat:", para(tahsilat))
    if satislar:
        en_cok = max(satislar.values())
        liderler = []
        for kod, adet in satislar.items():
            if adet == en_cok:
                liderler.append(MENU[kod][0])
        print(f"En çok satılan ({en_cok} adet):", ", ".join(liderler))


def main():
    siparis_sayisi = 0
    tahsilat = 0
    satislar = {}
    while True:
        print("\nAKILLI KAFE   1. Yeni sipariş   0. Gün sonu ve çıkış")
        if secim_al("Seçim: ", ("1", "0")) == "0":
            break
        sonuc = siparis_al()
        if sonuc:
            sepet, odenecek = sonuc
            siparis_sayisi += 1
            tahsilat += odenecek
            for kod, adet in sepet.items():
                satislar[kod] = satislar.get(kod, 0) + adet

    gun_sonu_yaz(siparis_sayisi, tahsilat, satislar)


if __name__ == "__main__":
    main()
