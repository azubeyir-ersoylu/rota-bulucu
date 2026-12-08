"""data/istanbul_ag.json dosyasını data/kaynak/ içindeki açık veriden üretir.

ibb_rayli_sistem_istasyonlari.geojson: İBB Açık Veri "Raylı Sistem İstasyon POI Verisi", istasyon koordinatları.
  Durakların sırası bu dosyada yok, aşağıdaki HATLAR listesinde.
metrobus_duraklar.csv: İETT GTFS verisinden 34G (Beylikdüzü - Söğütlüçeşme) seferinin durakları.

Vapur iskelelerini açık veride bulamadım, koordinatları elle girdim (yaklaşık).

Kullanım:  python veri_hazirla.py
"""

import csv
import json
import os

KOK = os.path.dirname(os.path.abspath(__file__))
KAYNAK = os.path.join(KOK, "data", "kaynak")
CIKTI = os.path.join(KOK, "data", "istanbul_ag.json")

# Her hat: (kod, tür, görünen ad, İBB veri setindeki PROJE_ADI öneki, durak listesi)
# Durak: "Görünen ad" ya da ("Görünen ad", "İBB veri setindeki ad") ikilisi.
HATLAR = [
    ("M1A", "metro", "Yenikapı - Atatürk Havalimanı", "M1A ", [
        "Yenikapı", "Aksaray", ("Emniyet-Fatih", "Emniyet - Fatih"), ("Topkapı-Ulubatlı", "Topkapı - Ulubatlı"),
        ("Bayrampaşa-Maltepe", "Bayrampaşa"), "Sağmalcılar", "Kocatepe", "Otogar", "Terazidere",
        ("Davutpaşa-YTÜ", "Davutpaşa - YTÜ"), "Merter", "Zeytinburnu", ("Bakırköy-İncirli", "Bakırköy"),
        "Bahçelievler", ("Ataköy-Şirinevler", "Ataköy - Şirinevler"), "Yenibosna",
        ("DTM-İstanbul Fuar Merkezi", "Dünya  Ticaret Merkezi"), ("Atatürk Havalimanı", "Havaalanı")]),
    ("M2", "metro", "Yenikapı - Hacıosman", "M2 ", [
        "Yenikapı", ("Vezneciler", "Vezneciler - İstanbul Ünv."), "Haliç", ("Şişhane", "Şişhane - Zemin İstanbul"),
        "Taksim", "Osmanbey", ("Şişli-Mecidiyeköy", "Şişli"), "Gayrettepe", "Levent", "4. Levent",
        ("Sanayi Mahallesi", "Sanayi Mah."), ("İTÜ-Ayazağa", "İTÜ Ayazağa"), "Atatürk Oto Sanayi",
        "Darüşşafaka", "Hacıosman"]),
    ("M4", "metro", "Kadıköy - Sabiha Gökçen Havalimanı", "M4 Kadıköy", [
        "Kadıköy", "Ayrılık Çeşmesi", "Acıbadem", "Ünalan", "Göztepe", "Yenisahra", "Kozyatağı", "Bostancı",
        "Küçükyalı", "Maltepe", "Huzurevi", "Gülsuyu", "Esenkent", ("Hastane-Adliye", "Hastane - Adliye"),
        "Soğanlık", "Kartal", ("Yakacık-Adnan Kahveci", "Yakacık - Adnan Kahveci"), "Pendik", "Tavşantepe",
        ("Fevzi Çakmak", "Fevzi Çakmak - Hastane"), ("Yayalar", "Yayalar - Şeyhli"), "Kurtköy",
        ("Sabiha Gökçen Havalimanı", "Sabiha Gökçen")]),
    ("M5", "metro", "Üsküdar - Çekmeköy", "M5 Üsküdar", [
        "Üsküdar", ("Fıstıkağacı", "Fıstık Ağacı"), "Bağlarbaşı", "Altunizade", "Kısıklı", "Bulgurlu",
        "Ümraniye", "Çarşı", "Yamanevler", "Çakmak", "Ihlamurkuyu", "Altınşehir",
        ("İmam Hatip Lisesi", "İmam Hatip"), "Dudullu", "Necip Fazıl", "Çekmeköy"]),
    ("M6", "metro", "Levent - Boğaziçi Ü./Hisarüstü", "M6", [
        "Levent", "Nispetiye", "Etiler", ("Boğaziçi Ü.-Hisarüstü", "Rumeli Hisarüstü")]),
    ("MARMARAY", "banliyo", "Marmaray (Halkalı - Gebze)", "Halkalı - Gebze", [
        "Halkalı", "Mustafa Kemal", "Küçükçekmece", "Florya", "Florya Akvaryum", "Yeşilköy", "Yeşilyurt",
        "Ataköy", "Bakırköy", "Yenimahalle", "Zeytinburnu", "Kazlıçeşme", "Yenikapı", "Sirkeci", "Üsküdar",
        "Ayrılık Çeşmesi", "Söğütlüçeşme", "Feneryolu", "Göztepe", "Erenköy", "Suadiye", "Bostancı",
        "Küçükyalı", "İdealtepe", "Süreyya Plajı", "Maltepe", "Cevizli", "Atalar", "Başak", "Kartal",
        "Yunus", "Pendik", "Kaynarca", "Tersane", "Güzelyalı", "Aydıntepe", "İçmeler", "Tuzla", "Çayırova",
        "Fatih", "Osmangazi", "Darıca", "Gebze"]),
    ("T1", "tramvay", "Kabataş - Bağcılar", "T1 ", [
        "Kabataş", "Fındıklı", "Tophane", "Karaköy", "Eminönü", "Sirkeci", "Gülhane", "Sultanahmet",
        "Çemberlitaş", ("Beyazıt-Kapalıçarşı", "Beyazıt"), ("Laleli-Üniversite", "Üniversite-Laleli"),
        "Aksaray", "Yusufpaşa", "Haseki", "Fındıkzade", ("Çapa-Şehremini", "Çapa"), "Pazartekke", "Topkapı",
        "Cevizlibağ", "Merkezefendi", "Seyitnizam", "Akşemsettin", "Zeytinburnu", "Mehmet Akif",
        "Merter Tekstil Merkezi", "Güngören", "Akıncılar", "Soğanlı", "Yavuz Selim Camii", "Güneştepe",
        "Bağcılar"]),
    ("F1", "funikuler", "Taksim - Kabataş Füniküleri", "F1 ", ["Taksim", "Kabataş"]),
]

# Metrobüs: GTFS'teki büyük harfli adlar -> okunur adlar (sıra GTFS'ten gelir)
METROBUS_ADLARI = {
    "SÖĞÜTLÜÇEŞME": "Söğütlüçeşme", "FİKİRTEPE": "Fikirtepe", "UZUNÇAYIR": "Uzunçayır", "ACIBADEM": "Acıbadem",
    "ALTUNİZADE": "Altunizade", "BURHANİYE": "Burhaniye", "15 TEMMUZ ŞEHİTLER KÖPRÜSÜ": "15 Temmuz Şehitler Köprüsü",
    "ZİNCİRLİKUYU": "Zincirlikuyu", "MECİDİYEKÖY": "Mecidiyeköy", "ÇAĞLAYAN": "Çağlayan",
    "OKMEYDANI HASTANE": "Okmeydanı Hastane", "DARÜLACEZE PERPA": "Darülaceze-Perpa", "OKMEYDANI": "Okmeydanı",
    "HALICIOĞLU": "Halıcıoğlu", "AYVANSARAY EYÜPSULTAN": "Ayvansaray-Eyüpsultan", "EDİRNEKAPI": "Edirnekapı",
    "BAYRAMPAŞA - MALTEPE / KOÇ ÜNİVERSİTESİ HASTANESİ": "Bayrampaşa-Maltepe",
    "TOPKAPI - ŞEHİT MUSTAFA CAMBAZ": "Topkapı-Şehit Mustafa Cambaz", "CEVİZLİBAĞ": "Cevizlibağ",
    "MERTER": "Merter", "ZEYTİNBURNU": "Zeytinburnu", "İNCİRLİ": "İncirli", "BAHÇELİEVLER": "Bahçelievler",
    "ŞİRİNEVLER": "Şirinevler", "YENİBOSNA": "Yenibosna", "SEFAKÖY": "Sefaköy", "BEŞYOL": "Beşyol",
    "FLORYA": "Florya", "CENNET MAHALLESİ": "Cennet Mahallesi", "KÜÇÜKÇEKMECE": "Küçükçekmece",
    "İBB SOSYAL TESİSLERİ": "İBB Sosyal Tesisleri", "ŞÜKRÜBEY": "Şükrübey",
    "AVCILAR MRK.ÜNV.KMP.": "Avcılar Merkez Üniversite Kampüsü", "CİHANGİR - ÜNİV.MAH.": "Cihangir-Üniversite Mahallesi",
    "MUSTAFA KEMALPAŞA": "Mustafa Kemal Paşa", "SAADETDERE MAHALLESİ": "Saadetdere Mahallesi",
    "H.SANAYİ": "Haramidere Sanayi", "HARAMİDERE": "Haramidere", "GÜZELYURT": "Güzelyurt",
    "BEYLİKDÜZÜ": "Beylikdüzü", "B.BELEDİYE": "Beylikdüzü Belediye", "CUMHURİYET MAHALLESİ": "Cumhuriyet Mahallesi",
    "BEYKENT": "Beykent", "B.SONDURAK": "Beylikdüzü Sondurak",
}

HAT_TURLERI = {
    # hız: ortalama seyir hızı; durak_bekleme: her durakta kapı açık kalma süresi
    "metro":     {"hiz_kmsa": 40, "durak_bekleme_dk": 0.5},
    "banliyo":   {"hiz_kmsa": 55, "durak_bekleme_dk": 0.75},
    "metrobus":  {"hiz_kmsa": 33, "durak_bekleme_dk": 0.5},
    "tramvay":   {"hiz_kmsa": 20, "durak_bekleme_dk": 0.5},
    "funikuler": {"hiz_kmsa": 15, "durak_bekleme_dk": 0.5},
    "vapur":     {"hiz_kmsa": 18, "durak_bekleme_dk": 1.0},
}

# Gündüz ortalama sefer aralığı (dk). Beklenen bekleme = aralık / 2.
SEFER_ARALIGI = {
    "M1A": 5, "M2": 4, "M4": 5, "M5": 5, "M6": 6, "T1": 5, "F1": 4,
    "MARMARAY": 8, "METROBUS": 1, "VAPUR": 20,
}
SEFER_KAYNAK = (
    "Metro/tramvay/füniküler: Metro İstanbul'un açıkladığı genel aralık (zirvede 3-4 dk, diğer saatlerde 6-12 dk) "
    "için gündüz ortalaması varsayıldı. Marmaray: merkez bölümde yaklaşık 8 dk (Halkalı-Gebze 15 dk + Ataköy-Pendik "
    "ek seferleri). Metrobüs: İETT GTFS'inde hafta içi 07-20 arası her yönde ~2.200 sefer (aralık < 1 dk); her "
    "seferin her duraktan geçmediği düşünülerek 1 dk alındı. Vapur: Şehir Hatları gündüz ortalaması varsayımı."
)

ISKELELER = [
    {"ad": "Kadıköy İskelesi", "enlem": 40.9925, "boylam": 29.023},
    {"ad": "Karaköy İskelesi", "enlem": 41.0215, "boylam": 28.9765},
    {"ad": "Eminönü İskelesi", "enlem": 41.018, "boylam": 28.973},
    {"ad": "Üsküdar İskelesi", "enlem": 41.027, "boylam": 29.013},
    {"ad": "Beşiktaş İskelesi", "enlem": 41.0415, "boylam": 29.006},
]
VAPUR_SEFERLERI = [
    ["Kadıköy İskelesi", "Karaköy İskelesi"], ["Kadıköy İskelesi", "Eminönü İskelesi"],
    ["Kadıköy İskelesi", "Beşiktaş İskelesi"], ["Üsküdar İskelesi", "Eminönü İskelesi"],
    ["Üsküdar İskelesi", "Karaköy İskelesi"], ["Üsküdar İskelesi", "Beşiktaş İskelesi"],
]


def ibb_istasyonlari():
    with open(os.path.join(KAYNAK, "ibb_rayli_sistem_istasyonlari.geojson"), encoding="utf-8") as f:
        ozellikler = json.load(f)["features"]
    return [(o["properties"]["PROJE_ADI"], o["properties"]["ISTASYON"].strip(),
             o["geometry"]["coordinates"][1], o["geometry"]["coordinates"][0])
            for o in ozellikler if o["properties"]["PROJE_ASAMA"] == "Mevcut Hattaki İstasyon"]


def main():
    ibb = ibb_istasyonlari()
    hatlar = {}
    for kod, tur, ad, proje, duraklar in HATLAR:
        liste = []
        for d in duraklar:
            gorunen, resmi = (d, d) if isinstance(d, str) else d
            eslesen = [(lat, lon) for p, isim, lat, lon in ibb if p.startswith(proje) and isim == resmi]
            if not eslesen:
                raise SystemExit(f"İBB verisinde bulunamadı: {kod} / {resmi}")
            lat, lon = eslesen[0]
            liste.append({"ad": gorunen, "enlem": round(lat, 6), "boylam": round(lon, 6)})
        hatlar[kod] = {"ad": ad, "tur": tur, "duraklar": liste}

    with open(os.path.join(KAYNAK, "metrobus_duraklar.csv"), encoding="utf-8") as f:
        mb = list(csv.DictReader(f))
    hatlar["METROBUS"] = {"ad": "Metrobüs (Söğütlüçeşme - Beylikdüzü)", "tur": "metrobus", "duraklar": [
        {"ad": METROBUS_ADLARI[r["durak_gtfs"].strip()], "enlem": round(float(r["enlem"]), 6),
         "boylam": round(float(r["boylam"]), 6)} for r in mb]}
    # Metrobüs adı, aynı yerdeki raylı istasyonla çakışırsa sorun değil: "Hat:Durak" düğüm kimliği benzersizdir.

    for kod in hatlar:
        hatlar[kod]["sefer_araligi_dk"] = SEFER_ARALIGI[kod]

    veri = {
        "aciklama": "İstanbul raylı sistem, metrobüs ve vapur ağı. İstasyon koordinatları İBB Açık Veri "
                    "(Raylı Sistem İstasyon POI Verisi), metrobüs durakları İETT GTFS verisinden; "
                    "vapur iskeleleri yaklaşık. Üreten: veri_hazirla.py",
        "hat_turleri": HAT_TURLERI,
        "hat_kivrim_katsayisi": 1.15,
        "yurume": {"hiz_kmsa": 4.5, "kivrim_katsayisi": 1.3, "max_mesafe_m": 700, "aktarma_cezasi_dk": 1.5},
        "sefer_araligi_kaynak": SEFER_KAYNAK,
        "vapur": {"sefer_araligi_dk": SEFER_ARALIGI["VAPUR"]},
        "hatlar": hatlar,
        "iskeleler": ISKELELER,
        "vapur_seferleri": VAPUR_SEFERLERI,
    }
    with open(CIKTI, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)
    n = sum(len(h["duraklar"]) for h in hatlar.values()) + len(ISKELELER)
    print(f"{CIKTI} yazıldı: {len(hatlar)} hat, {n} düğüm")


if __name__ == "__main__":
    main()
