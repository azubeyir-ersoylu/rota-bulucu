"""Graf yapısı ve veri yükleme testleri.  Çalıştırma:  python -m unittest discover testler"""
import unittest

from rota_bulucu.graf import Edge, Graph, Node
from rota_bulucu.veri_yukle import haversine_m, load_graph


class GraphTemelTest(unittest.TestCase):
    def setUp(self):
        self.g = Graph()
        for i, ad in enumerate(["A", "B", "C"]):
            self.g.add_node(Node(f"X:{ad}", ad, "X", 41.0, 29.0 + i / 100))

    def test_cift_yonlu_kenar(self):
        self.g.add_edge("X:A", "X:B", 2.5, Edge.RIDE, "X")
        self.assertEqual([e.to for e in self.g.neighbors("X:A")], ["X:B"])
        self.assertEqual([e.to for e in self.g.neighbors("X:B")], ["X:A"])
        self.assertEqual(self.g.edge_count(), 2)

    def test_tek_yonlu_kenar(self):
        self.g.add_edge("X:A", "X:C", 1, Edge.RIDE, bidirectional=False)
        self.assertEqual(self.g.neighbors("X:C"), [])

    def test_negatif_agirlik_reddedilir(self):
        with self.assertRaises(ValueError):
            self.g.add_edge("X:A", "X:B", -1, Edge.RIDE)

    def test_bilinmeyen_dugum(self):
        with self.assertRaises(KeyError):
            self.g.add_edge("X:A", "YOK", 1, Edge.RIDE)

    def test_ayni_id_iki_kez_eklenemez(self):
        with self.assertRaises(ValueError):
            self.g.add_node(Node("X:A", "A", "X", 0, 0))


class HaversineTest(unittest.TestCase):
    def test_ayni_nokta_sifir(self):
        self.assertEqual(haversine_m(41, 29, 41, 29), 0)

    def test_bilinen_mesafe(self):
        # 1 derece enlem ~ 111 km
        self.assertAlmostEqual(haversine_m(41, 29, 42, 29) / 1000, 111.2, delta=0.5)


class IstanbulAgiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = load_graph()

    def test_boyut(self):
        self.assertGreaterEqual(self.g.node_count(), 100)

    def test_yenikapi_aktarma_merkezi(self):
        hatlar = {self.g.node(i).line for i in self.g.nodes_named("Yenikapı")}
        self.assertEqual(hatlar, {"M1A", "M2", "MARMARAY"})
        komsular = {e.to for e in self.g.neighbors("M2:Yenikapı") if e.kind == Edge.TRANSFER}
        self.assertIn("M1A:Yenikapı", komsular)
        self.assertIn("MARMARAY:Yenikapı", komsular)

    def test_uzak_ayni_adli_duraklar_baglanmaz(self):
        # M4 Göztepe ile Marmaray Göztepe aynı adlı ama ~2 km uzak: aktarma olmamalı
        komsular = {e.to for e in self.g.neighbors("M4:Göztepe")}
        self.assertNotIn("MARMARAY:Göztepe", komsular)

    def test_koordinatlar_istanbul_icinde(self):
        """Resmi veriden gelen koordinatlar Marmaray (Gebze) ve metrobüs (Beylikdüzü) uçları dahil bölge içinde olmalı."""
        for n in self.g.nodes():
            self.assertTrue(40.75 < n.lat < 41.2 and 28.55 < n.lon < 29.45, n.id)

    def test_ardisik_duraklar_yakin(self):
        """Durak sırası doğru mu? Aynı hattaki ardışık iki durak 4,5 km'den uzak olmamalı."""
        from rota_bulucu.veri_yukle import haversine_m
        for n in self.g.nodes():
            for e in self.g.neighbors(n.id):
                if e.kind == Edge.RIDE and e.line != "VAPUR":
                    m = self.g.node(e.to)
                    self.assertLess(haversine_m(n.lat, n.lon, m.lat, m.lon), 4500, f"{n.id}->{e.to}")

    def test_agirliklar_makul(self):
        for n in self.g.nodes():
            for e in self.g.neighbors(n.id):
                self.assertGreater(e.weight, 0)
                self.assertLess(e.weight, 30, f"{n.id}->{e.to} {e.weight:.1f} dk")

    def test_tum_ag_bagli(self):
        # Kendi yığınımızla (stack) derinlik öncelikli gezinme: her durağa ulaşılabilmeli
        bas = "M2:Taksim"
        ziyaret, yigin = {bas}, [bas]
        while yigin:
            u = yigin.pop()
            for e in self.g.neighbors(u):
                if e.to not in ziyaret:
                    ziyaret.add(e.to)
                    yigin.append(e.to)
        self.assertEqual(len(ziyaret), self.g.node_count())


if __name__ == "__main__":
    unittest.main()
