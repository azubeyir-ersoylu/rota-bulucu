"""Rota Bulucu komut satırı programı.

Kullanım:
  python rota_bul.py                              # etkileşimli: durak adlarını sorar, öneri verir
  python rota_bul.py "Kadıköy" "Taksim"           # doğrudan
  python rota_bul.py kadikoy taksim --harita      # rotayı haritaya da çizer (rota.html)
  python rota_bul.py kadikoy taksim --sirala aktarma   # alternatifleri aktarma sayısına göre sırala
"""
import argparse
import sys

from rota_bulucu.algoritmalar import a_yildiz, alternatif_rotalar, bfs_en_az_aktarma, bfs_en_az_durak, dijkstra
from rota_bulucu.siralama import merge_sort
from rota_bulucu.trie import Trie, normalize
from rota_bulucu.veri_yukle import load_graph


def durak_coz(trie, girdi, soru=None):
    """Kullanıcının yazdığını gerçek durak adına çevirir; Trie ile öneri sunar."""
    while True:
        if girdi is None:
            girdi = input(soru)
        oneriler = trie.starts_with(girdi, limit=8)
        tam = [o for o in oneriler if normalize(o) == normalize(girdi.strip())]
        if tam:
            return tam[0]
        if len(oneriler) == 1:
            return oneriler[0]
        if not oneriler:
            print(f"  '{girdi}' ile başlayan durak yok.")
        else:
            print("  Bunlardan hangisi?")
            for i, o in enumerate(oneriler, 1):
                print(f"    {i}) {o}")
            secim = input("  Numara ya da ad: ").strip()
            if secim.isdigit() and 1 <= int(secim) <= len(oneriler):
                return oneriler[int(secim) - 1]
            girdi = secim
            continue
        if not sys.stdin.isatty():
            raise SystemExit(1)
        girdi = None


def main():
    p = argparse.ArgumentParser(description="İstanbul toplu taşıma rota bulucu")
    p.add_argument("baslangic", nargs="?")
    p.add_argument("varis", nargs="?")
    p.add_argument("--harita", action="store_true", help="rotayı rota.html dosyasına çiz")
    p.add_argument("--sirala", choices=["sure", "aktarma", "durak"], default="sure",
                   help="alternatif rotaların sıralama ölçütü (varsayılan: sure)")
    args = p.parse_args()

    g = load_graph()
    trie = Trie()
    for ad in g.station_names():
        trie.insert(ad)

    bas = durak_coz(trie, args.baslangic, "Nereden? ")
    var = durak_coz(trie, args.varis, "Nereye?  ")
    print(f"\n{bas}  ->  {var}\n")

    en_hizli = dijkstra(g, bas, var)
    print(f"EN HIZLI ROTA: ~{en_hizli.toplam_sure:.0f} dk, {en_hizli.aktarma_sayisi} aktarma")
    print(en_hizli.tarif())

    print("\nALGORİTMA KARŞILAŞTIRMASI")
    print(f"  {'Algoritma':<26}{'Süre':>8}{'Aktarma':>9}{'Durak':>7}{'Açılan düğüm':>14}{'Çalışma':>11}")
    for f in (dijkstra, a_yildiz, bfs_en_az_durak, bfs_en_az_aktarma):
        r = f(g, bas, var)
        print(f"  {r.algoritma:<26}{r.toplam_sure:>6.1f}dk{r.aktarma_sayisi:>9}{r.durak_sayisi:>7}"
              f"{r.ziyaret_edilen:>14}{r.sure_ms:>9.3f}ms")

    ölçüt = {"sure": lambda r: (r.toplam_sure, r.aktarma_sayisi),
             "aktarma": lambda r: (r.aktarma_sayisi, r.toplam_sure),
             "durak": lambda r: (r.durak_sayisi, r.toplam_sure)}[args.sirala]
    alternatifler = merge_sort(alternatif_rotalar(g, bas, var, k=4), key=ölçüt)
    print(f"\nALTERNATİF ROTALAR ({args.sirala} ölçütüne göre merge sort ile sıralı)")
    for i, r in enumerate(alternatifler, 1):
        hatlar = " > ".join(b.hat for b in r.bacaklar if b.tur == "yolculuk")
        print(f"  {i}) ~{r.toplam_sure:.0f} dk, {r.aktarma_sayisi} aktarma, {r.durak_sayisi} durak   [{hatlar}]")

    if args.harita:
        from rota_bulucu.harita import rota_ciz
        print("\nHarita:", rota_ciz(g, alternatifler, "rota.html"))


if __name__ == "__main__":
    main()
