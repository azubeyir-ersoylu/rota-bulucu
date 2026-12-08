"""Rota bulma algoritmaları (MinHeap ve Deque yapilar.py'den).

Başlangıç ve varış durak adı olarak veriliyor (ör. "Yenikapı"). Aynı adda birden çok düğüm olabildiği için
(M1A:Yenikapı, M2:Yenikapı, ...) o adın bütün düğümleri baştan kuyruğa konuyor ve varış adındaki herhangi bir
düğüme gelince duruluyor. Dijkstra ve A*'da başlangıç maliyeti o hattın ortalama beklemesi.

Dijkstra ve A*: en kısa süre, O((V + E) log V)
BFS: en az durak, O(V + E)
0-1 BFS: en az aktarma, O(V + E)
"""

import time

from .graf import Edge
from .rota import Rota
from .veri_yukle import haversine_m
from .yapilar import Deque, MinHeap


class RotaBulunamadi(Exception):
    pass


def _dugumler(g, ad):
    ids = g.nodes_named(ad)
    if not ids:
        raise KeyError(f"Böyle bir durak yok: {ad!r}")
    return ids


def _yol_kur(onceki, son):
    yol = [son]
    while onceki[yol[-1]] is not None:
        yol.append(onceki[yol[-1]])
    yol.reverse()
    return yol


# Dijkstra ve A*
def _en_iyi_oncelikli(g, baslangic, varis, sezgisel, agirlik, ad):
    """Dijkstra ve A* için ortak kod, sezgisel None ise Dijkstra.

    decrease-key yok: mesafe iyileşince yığına yeni kayıt ekleniyor, eski kayıt çıkınca
    kesin kümesine bakılıp atlanıyor (lazy deletion). Yığında en fazla E kayıt oluyor.
    """
    t0 = time.perf_counter()
    kaynaklar = _dugumler(g, baslangic)
    hedefler = set(_dugumler(g, varis))
    h = sezgisel or (lambda _u: 0.0)

    mesafe, onceki = {}, {}
    yigin = MinHeap()
    for s in kaynaklar:
        mesafe[s], onceki[s] = g.ilk_bekleme(s), None
        yigin.push(mesafe[s] + h(s), s)

    kesin, acilan = set(), []
    while not yigin.is_empty():
        _, u = yigin.pop()
        if u in kesin:
            continue                    # bayat kayıt
        kesin.add(u)
        acilan.append(u)
        if u in hedefler:
            rota = Rota(g, _yol_kur(onceki, u), ad, len(kesin), (time.perf_counter() - t0) * 1000)
            rota.acilan = acilan
            return rota
        # başlangıçtan yürüyerek ayrılan kişi o hattın aracını beklemiyor
        taban = mesafe[u] - g.ilk_bekleme(u) if onceki[u] is None else mesafe[u]
        for e in g.neighbors(u):
            if e.to in kesin:
                continue
            yeni = (taban if e.kind == Edge.TRANSFER else mesafe[u]) + agirlik(u, e)
            if yeni < mesafe.get(e.to, float("inf")):
                mesafe[e.to], onceki[e.to] = yeni, u
                yigin.push(yeni + h(e.to), e.to)
    raise RotaBulunamadi(f"{baslangic} -> {varis} arasında rota yok")


def _ham_agirlik(_u, e):
    return e.weight


def dijkstra(g, baslangic, varis, agirlik=_ham_agirlik):
    """En kısa süreli rota."""
    return _en_iyi_oncelikli(g, baslangic, varis, None, agirlik, "Dijkstra")


def _en_yuksek_hiz_kmsa(g):
    """Sezgisel için ağdaki en yüksek hız (gerçek süreyi aşmasın diye)."""
    return g.max_hiz_kmsa or 55.0


def a_yildiz(g, baslangic, varis, agirlik=_ham_agirlik):
    """A*: f(n) = g(n) + h(n), h(n) = hedefe kuş uçuşu mesafe / ağdaki en yüksek hız.

    Hiçbir araç en yüksek hızdan hızlı gidemediği ve yol kuş uçuşundan kısa olamadığı için h gerçek
    kalan süreyi geçmiyor (admissible). h(u) <= w(u,v) + h(v) de sağlanıyor (consistent), o yüzden
    lazy deletion ile de en iyi rota bulunuyor. Hedefin ters tarafındaki düğümler daha az açılıyor.
    """
    hedefler = [g.node(i) for i in _dugumler(g, varis)]
    hiz_m_dk = _en_yuksek_hiz_kmsa(g) * 1000 / 60

    def h(u):
        n = g.node(u)
        return min(haversine_m(n.lat, n.lon, t.lat, t.lon) for t in hedefler) / hiz_m_dk

    return _en_iyi_oncelikli(g, baslangic, varis, h, agirlik, "A*")


# BFS ve 0-1 BFS
def bfs_en_az_durak(g, baslangic, varis):
    """Ağırlıklara bakmadan en az kenardan geçen rotayı bulur."""
    t0 = time.perf_counter()
    hedefler = set(_dugumler(g, varis))
    onceki, kuyruk = {}, Deque()
    for s in _dugumler(g, baslangic):
        onceki[s] = None
        kuyruk.push_back(s)
    acilan = []
    while not kuyruk.is_empty():
        u = kuyruk.pop_front()
        acilan.append(u)
        if u in hedefler:
            r = Rota(g, _yol_kur(onceki, u), "BFS (en az durak)", len(acilan), (time.perf_counter() - t0) * 1000)
            r.acilan = acilan
            return r
        for e in g.neighbors(u):
            if e.to not in onceki:
                onceki[e.to] = u
                kuyruk.push_back(e.to)
    raise RotaBulunamadi(f"{baslangic} -> {varis} arasında rota yok")


def bfs_en_az_aktarma(g, baslangic, varis):
    """0-1 BFS: aynı hatta ilerlemek 0, aktarma kenarı 1 maliyetli.

    0 maliyetli kenarla gelinen düğüm kuyruğun başına, 1 maliyetliyle gelinen sonuna ekleniyor.
    Kuyruk aktarma sayısına göre sıralı kaldığı için heap gerekmiyor, süre O(V + E).
    """
    t0 = time.perf_counter()
    hedefler = set(_dugumler(g, varis))
    mesafe, onceki, kuyruk = {}, {}, Deque()
    for s in _dugumler(g, baslangic):
        mesafe[s], onceki[s] = 0, None
        kuyruk.push_back(s)
    kesin, acilan = set(), []
    while not kuyruk.is_empty():
        u = kuyruk.pop_front()
        if u in kesin:
            continue
        kesin.add(u)
        acilan.append(u)
        if u in hedefler:
            r = Rota(g, _yol_kur(onceki, u), "0-1 BFS (en az aktarma)", len(kesin),
                     (time.perf_counter() - t0) * 1000)
            r.acilan = acilan
            return r
        for e in g.neighbors(u):
            w = 1 if e.kind == Edge.TRANSFER else 0
            if mesafe[u] + w < mesafe.get(e.to, float("inf")):
                mesafe[e.to], onceki[e.to] = mesafe[u] + w, u
                (kuyruk.push_front if w == 0 else kuyruk.push_back)(e.to)
    raise RotaBulunamadi(f"{baslangic} -> {varis} arasında rota yok")


# Alternatif rotalar
def alternatif_rotalar(g, baslangic, varis, k=4, ceza=1.6, max_deneme=12):
    """Ceza yöntemiyle k farklı rota bulur.

    Dijkstra çalıştırılıyor, bulunan rotanın kenarları 'ceza' ile çarpılıyor ve tekrar çalıştırılıyor;
    böylece sonraki seferde başka hatlar seçiliyor. Rotaların süresi yine gerçek ağırlıklarla hesaplanıyor
    (Rota sınıfı graftaki kenarları okuyor). Aynı rota iki kez eklenmiyor. Yeterli rota çıkmazsa
    en az aktarmalı rota da ekleniyor.
    """
    carpanlar = {}   # (u, v) -> ceza çarpanı

    def agirlik(u, e):
        return e.weight * carpanlar.get((u, e.to), 1.0)

    rotalar, imzalar = [], set()

    def ekle(r):
        if r.imza() not in imzalar:
            imzalar.add(r.imza())
            r.algoritma = "Alternatif"
            rotalar.append(r)

    for _ in range(max_deneme):
        if len(rotalar) >= k:
            break
        r = dijkstra(g, baslangic, varis, agirlik)
        ekle(r)
        for u, v in zip(r.dugumler, r.dugumler[1:]):
            carpanlar[(u, v)] = carpanlar.get((u, v), 1.0) * ceza
            carpanlar[(v, u)] = carpanlar.get((v, u), 1.0) * ceza
    if len(rotalar) < k:
        ekle(bfs_en_az_aktarma(g, baslangic, varis))
    return rotalar
