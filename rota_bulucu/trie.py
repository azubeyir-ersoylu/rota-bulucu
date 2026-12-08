"""Durak adlarını tamamlamak için Trie.

Türkçe harflere duyarsız ("kadikoy" ile "Kadıköy" eşleşiyor) ve adın içindeki kelimelerden de
aranabiliyor ("fuar" -> "DTM-İstanbul Fuar Merkezi").
Ekleme O(L), önek arama O(P + K) (P önek uzunluğu, K alt ağaçtaki düğüm sayısı). Liste ile yapsaydık
her aramada bütün durakları gezmek gerekirdi.
"""

from .siralama import merge_sort

_TR = str.maketrans({"ı": "i", "İ": "i", "I": "i", "ö": "o", "Ö": "o", "ü": "u", "Ü": "u",
                     "ş": "s", "Ş": "s", "ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g",
                     "â": "a", "Â": "a", "î": "i", "û": "u"})


def normalize(metin):
    return metin.translate(_TR).lower()


class _TrieNode:
    __slots__ = ("cocuklar", "adlar")

    def __init__(self):
        self.cocuklar = {}   # karakter -> _TrieNode
        self.adlar = set()   # bu noktada biten anahtarların gerçek durak adları


class Trie:
    def __init__(self):
        self._kok = _TrieNode()
        self._adet = 0

    def __len__(self):
        return self._adet

    def _ekle_anahtar(self, anahtar, ad):
        d = self._kok
        for ch in anahtar:
            d = d.cocuklar.setdefault(ch, _TrieNode())
        d.adlar.add(ad)

    def insert(self, ad):
        """Durak adını tam haliyle ve içindeki her kelimenin başından itibaren ekler."""
        n = normalize(ad)
        self._ekle_anahtar(n, ad)
        for i in range(1, len(n)):
            if not n[i - 1].isalnum() and n[i].isalnum():   # yeni kelime başlangıcı
                self._ekle_anahtar(n[i:], ad)
        self._adet += 1

    def contains(self, ad):
        d = self._dugum(normalize(ad))
        return d is not None and ad in d.adlar

    def _dugum(self, onek):
        d = self._kok
        for ch in onek:
            d = d.cocuklar.get(ch)
            if d is None:
                return None
        return d

    def starts_with(self, onek, limit=10):
        """Öneki taşıyan durak adları: önce adın başından eşleşenler, sonra alfabetik."""
        p = normalize(onek.strip())
        d = self._dugum(p)
        if d is None:
            return []
        bulunan, yigin = set(), [d]
        while yigin:                       # alt ağacı yığın ile gez (DFS)
            u = yigin.pop()
            bulunan |= u.adlar
            yigin.extend(u.cocuklar.values())
        sirali = merge_sort(bulunan, key=lambda ad: (not normalize(ad).startswith(p), normalize(ad)))
        return sirali[:limit]
