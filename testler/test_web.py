"""Web API testleri (sunucuyu açmadan, fonksiyonları doğrudan çağırır)."""
import unittest

import web_arayuz as w


class WebApiTest(unittest.TestCase):
    def test_ag(self):
        d = w.api_ag()
        self.assertEqual(d["ozet"]["dugum"], len(d["dugumler"]))
        self.assertEqual(d["ozet"]["yonlu_kenar"], 2 * len(d["kenarlar"]))

    def test_rota(self):
        kod, d = w.api_rota("Kadıköy", "Taksim", "aktarma")
        self.assertEqual(kod, 200)
        self.assertEqual(len(d["karsilastirma"]), 4)
        self.assertEqual(d["en_hizli"]["algoritma"], "Dijkstra")
        aktarmalar = [r["aktarma"] for r in d["alternatifler"]]
        self.assertEqual(aktarmalar, sorted(aktarmalar))     # merge sort ile sıralı gelmeli
        for r in d["karsilastirma"]:
            self.assertEqual(len(r["acilan"]), r["acilan_dugum"])

    def test_hatalar(self):
        self.assertEqual(w.api_rota("Kadıköy", "Kadıköy", "sure")[0], 400)
        self.assertEqual(w.api_rota("Kadıköy", "Yok", "sure")[0], 404)


if __name__ == "__main__":
    unittest.main()
