import random
import unittest

from rota_bulucu.siralama import heap_sort, insertion_sort, merge_sort, quick_sort
from rota_bulucu.trie import Trie
from rota_bulucu.yapilar import Deque, MinHeap


class MinHeapTest(unittest.TestCase):
    def test_rastgele_sirali_cikar(self):
        rng = random.Random(1)
        for _ in range(50):
            sayilar = [rng.randint(-100, 100) for _ in range(rng.randint(0, 200))]
            h = MinHeap()
            for x in sayilar:
                h.push(x, x)
            self.assertEqual([h.pop()[0] for _ in range(len(h))], sorted(sayilar))

    def test_esit_oncelik_eklenme_sirasi(self):
        h = MinHeap()
        for ad in "abc":
            h.push(1, ad)
        self.assertEqual([h.pop()[1] for _ in range(3)], ["a", "b", "c"])

    def test_bos_yigin(self):
        with self.assertRaises(IndexError):
            MinHeap().pop()

    def test_heap_ozelligi(self):
        h = MinHeap()
        for x in random.Random(2).sample(range(1000), 300):
            h.push(x, None)
        a = h._a
        for i in range(len(a)):
            for c in (2 * i + 1, 2 * i + 2):
                if c < len(a):
                    self.assertLessEqual(a[i][0], a[c][0])


class DequeTest(unittest.TestCase):
    def test_iki_uc(self):
        d = Deque()
        d.push_back(2); d.push_back(3); d.push_front(1); d.push_front(0)
        self.assertEqual([d.pop_front() for _ in range(4)], [0, 1, 2, 3])
        self.assertTrue(d.is_empty())
        with self.assertRaises(IndexError):
            d.pop_front()


class SiralamaTest(unittest.TestCase):
    ALGOS = [merge_sort, quick_sort, heap_sort, insertion_sort]

    def test_rastgele_listeler(self):
        rng = random.Random(3)
        for _ in range(100):
            a = [rng.randint(0, 20) for _ in range(rng.randint(0, 60))]
            for f in self.ALGOS:
                self.assertEqual(f(a), sorted(a), f.__name__)

    def test_ozel_durumlar(self):
        for f in self.ALGOS:
            for a in ([], [1], list(range(50)), list(range(50, 0, -1)), [7] * 30):
                self.assertEqual(f(a), sorted(a), f.__name__)

    def test_girdiyi_degistirmez(self):
        a = [3, 1, 2]
        for f in self.ALGOS:
            f(a)
        self.assertEqual(a, [3, 1, 2])

    def test_merge_sort_kararli(self):
        kayitlar = [(2, "a"), (1, "b"), (2, "c"), (1, "d")]
        self.assertEqual(merge_sort(kayitlar, key=lambda r: r[0]), [(1, "b"), (1, "d"), (2, "a"), (2, "c")])


class TrieTest(unittest.TestCase):
    def setUp(self):
        self.t = Trie()
        for ad in ["Kadıköy", "Kadıköy İskelesi", "Kartal", "Şişhane", "Şişli-Mecidiyeköy", "DTM-İstanbul Fuar Merkezi"]:
            self.t.insert(ad)

    def test_onek(self):
        self.assertEqual(self.t.starts_with("Kad"), ["Kadıköy", "Kadıköy İskelesi"])
        self.assertEqual(self.t.starts_with("ka"), ["Kadıköy", "Kadıköy İskelesi", "Kartal"])

    def test_turkce_duyarsiz(self):
        self.assertEqual(self.t.starts_with("KADIKOY"), ["Kadıköy", "Kadıköy İskelesi"])
        self.assertEqual(self.t.starts_with("sis"), ["Şişhane", "Şişli-Mecidiyeköy"])

    def test_kelime_icinden(self):
        self.assertEqual(self.t.starts_with("fuar"), ["DTM-İstanbul Fuar Merkezi"])
        self.assertEqual(self.t.starts_with("mecid"), ["Şişli-Mecidiyeköy"])

    def test_bulunamayan_ve_contains(self):
        self.assertEqual(self.t.starts_with("xyz"), [])
        self.assertTrue(self.t.contains("Kartal"))
        self.assertFalse(self.t.contains("Kar"))


if __name__ == "__main__":
    unittest.main()
