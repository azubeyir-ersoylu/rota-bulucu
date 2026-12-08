import random
import unittest

from rota_bulucu.algoritmalar import (RotaBulunamadi, a_yildiz, alternatif_rotalar, bfs_en_az_aktarma,
                                      bfs_en_az_durak, dijkstra)
from rota_bulucu.graf import Edge, Graph, Node
from rota_bulucu.veri_yukle import load_graph


def bellman_ford(g, bas, var):
    """Referans çözüm: yavaş ama basit (O(V*E)). Dijkstra'yı doğrulamak için.

    Bekleme modeli sanal bir 'başla' düğümüyle kurulur: başla -> s kenarı s hattının beklemesi kadar,
    başla -> (s'den yürünen düğüm) kenarı yalnızca yürüme süresi kadardır (binilmeyen araç beklenmez).
    """
    INF = float("inf")
    d = {n.id: INF for n in g.nodes()}
    for s in g.nodes_named(bas):
        d[s] = min(d[s], g.ilk_bekleme(s))
        for e in g.neighbors(s):
            if e.kind == Edge.TRANSFER:
                d[e.to] = min(d[e.to], e.weight)
    for _ in range(g.node_count()):
        degisti = False
        for n in g.nodes():
            for e in g.neighbors(n.id):
                if d[n.id] + e.weight < d[e.to]:
                    d[e.to] = d[n.id] + e.weight
                    degisti = True
        if not degisti:
            break
    return min(d[t] for t in g.nodes_named(var))


class KucukGrafTest(unittest.TestCase):
    """Elle doğrulanabilir küçük örnek:  A -1- B -1- C  ve  A -5- C  (ayrı hat)"""

    def setUp(self):
        g = Graph()
        g.max_hiz_kmsa = 1e9
        for ad, hat in [("A", "X"), ("B", "X"), ("C", "X"), ("A", "Y"), ("C", "Y")]:
            g.add_node(Node(f"{hat}:{ad}", ad, hat, 41.0, 29.0))
        g.add_edge("X:A", "X:B", 1, Edge.RIDE, "X")
        g.add_edge("X:B", "X:C", 1, Edge.RIDE, "X")
        g.add_edge("Y:A", "Y:C", 5, Edge.RIDE, "Y")
        self.g = g

    def test_dijkstra(self):
        r = dijkstra(self.g, "A", "C")
        self.assertEqual(r.dugumler, ["X:A", "X:B", "X:C"])
        self.assertEqual(r.toplam_sure, 2)

    def test_bfs_en_az_durak(self):
        self.assertEqual(bfs_en_az_durak(self.g, "A", "C").dugumler, ["Y:A", "Y:C"])

    def test_baglantisiz(self):
        self.g.add_node(Node("Z:D", "D", "Z", 0, 0))
        with self.assertRaises(RotaBulunamadi):
            dijkstra(self.g, "A", "D")

    def test_olmayan_durak(self):
        with self.assertRaises(KeyError):
            dijkstra(self.g, "A", "Yok")


class IstanbulTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = load_graph()
        cls.adlar = sorted(cls.g.station_names())

    def test_dijkstra_bellman_ford_ile_ayni(self):
        rng = random.Random(4)
        for _ in range(60):
            a, b = rng.sample(self.adlar, 2)
            self.assertAlmostEqual(dijkstra(self.g, a, b).toplam_sure, bellman_ford(self.g, a, b), places=6,
                                   msg=f"{a}->{b}")

    def test_a_yildiz_her_cift_icin_optimal(self):
        """A*'ın sezgiseli kabul edilebilir: TÜM durak çiftlerinde Dijkstra ile aynı süre."""
        toplam_d = toplam_a = 0
        for a in self.adlar:
            for b in self.adlar:
                if a == b:
                    continue
                rd, ra = dijkstra(self.g, a, b), a_yildiz(self.g, a, b)
                self.assertAlmostEqual(rd.toplam_sure, ra.toplam_sure, places=6, msg=f"{a}->{b}")
                toplam_d += rd.ziyaret_edilen
                toplam_a += ra.ziyaret_edilen
        self.assertLess(toplam_a, toplam_d)   # A* toplamda daha az düğüm açmalı

    def test_bfs_en_az_durak_gercekten_en_az(self):
        rng = random.Random(5)
        for _ in range(60):
            a, b = rng.sample(self.adlar, 2)
            n_bfs = len(bfs_en_az_durak(self.g, a, b).dugumler)
            for f in (dijkstra, bfs_en_az_aktarma):
                self.assertLessEqual(n_bfs, len(f(self.g, a, b).dugumler))

    def test_en_az_aktarma(self):
        rng = random.Random(6)
        for _ in range(60):
            a, b = rng.sample(self.adlar, 2)
            k = lambda r: sum(1 for x in r.bacaklar if x.tur == "yuru")
            self.assertLessEqual(k(bfs_en_az_aktarma(self.g, a, b)), k(dijkstra(self.g, a, b)))

    def test_bilinen_rotalar(self):
        r = dijkstra(self.g, "Yenikapı", "Hacıosman")
        self.assertEqual(r.aktarma_sayisi, 0)          # M2 tek hat
        r = bfs_en_az_aktarma(self.g, "Levent", "Etiler")
        self.assertEqual([b.hat for b in r.bacaklar if b.tur == "yolculuk"], ["M6"])
        r = dijkstra(self.g, "Atatürk Havalimanı", "Sabiha Gökçen Havalimanı")
        self.assertIn("MARMARAY", [b.hat for b in r.bacaklar])   # Boğaz'ı Marmaray ile geçer

    def test_sik_sefer_avantajli(self):
        """Aktarma kenarı binilecek hattın beklemesini içerir: yön değişince ağırlık değişir."""
        def kenar(u, v):
            return next(e.weight for e in self.g.neighbors(u) if e.to == v)
        a, b = "MARMARAY:Söğütlüçeşme", "METROBUS:Söğütlüçeşme"
        fark = kenar(a, b) - kenar(b, a)   # metrobüse binmek (1 dk aralık) Marmaray'a (8 dk) binmekten kısa
        self.assertAlmostEqual(fark, self.g.bekleme_dk["METROBUS"] - self.g.bekleme_dk["MARMARAY"])

    def test_ilk_bekleme_toplama_dahil(self):
        r = dijkstra(self.g, "Yenikapı", "Hacıosman")
        self.assertAlmostEqual(r.ilk_bekleme, self.g.bekleme_dk["M2"])
        self.assertAlmostEqual(r.toplam_sure, r.ilk_bekleme + sum(b.sure for b in r.bacaklar))

    def test_alternatifler_farkli_ve_ilk_en_hizli(self):
        alts = alternatif_rotalar(self.g, "Kadıköy", "Taksim", k=4)
        self.assertGreaterEqual(len(alts), 3)
        self.assertEqual(len({r.imza() for r in alts}), len(alts))
        self.assertAlmostEqual(alts[0].toplam_sure, dijkstra(self.g, "Kadıköy", "Taksim").toplam_sure)


if __name__ == "__main__":
    unittest.main()
