"""Sıralama algoritmaları. Hepsi key alıyor ve yeni liste döndürüyor.

merge sort: her durumda n log n, O(n) ek bellek, kararlı
quick sort: ortalama n log n, en kötü n^2, kararlı değil
heap sort: n log n, burada MinHeap kullandığım için O(n) ek bellek, kararlı değil
insertion sort: en iyi n, ortalama ve en kötü n^2, kararlı

Rotaları merge sort ile sıralıyorum, çünkü kararlı olduğu için eşit değerlerde önceki sıra bozulmuyor.
"""

import random

from .yapilar import MinHeap


def _kimlik(x):
    return x


def merge_sort(liste, key=_kimlik):
    a = list(liste)
    if len(a) <= 1:
        return a
    orta = len(a) // 2
    sol, sag = merge_sort(a[:orta], key), merge_sort(a[orta:], key)
    sonuc, i, j = [], 0, 0
    while i < len(sol) and j < len(sag):
        if key(sag[j]) < key(sol[i]):   # eşitlikte soldakini al -> kararlılık
            sonuc.append(sag[j])
            j += 1
        else:
            sonuc.append(sol[i])
            i += 1
    sonuc.extend(sol[i:])
    sonuc.extend(sag[j:])
    return sonuc


def quick_sort(liste, key=_kimlik, rng=None):
    """Rastgele pivotlu, üç parçaya bölen (Dutch flag) quick sort.
    Rastgele pivot sıralı girdide n^2 olmasını engelliyor, üç parça da eşit elemanlar çokken işe yarıyor."""
    rng = rng or random.Random(0)
    a = list(liste)
    _qs(a, 0, len(a) - 1, key, rng)
    return a


def _qs(a, lo, hi, key, rng):
    while lo < hi:
        pivot = key(a[rng.randint(lo, hi)])
        lt, i, gt = lo, lo, hi
        while i <= gt:
            k = key(a[i])
            if k < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif pivot < k:
                a[gt], a[i] = a[i], a[gt]
                gt -= 1
            else:
                i += 1
        # küçük parçada özyineleme, büyükte döngü -> yığın derinliği O(log n)
        if lt - lo < hi - gt:
            _qs(a, lo, lt - 1, key, rng)
            lo = gt + 1
        else:
            _qs(a, gt + 1, hi, key, rng)
            hi = lt - 1


def heap_sort(liste, key=_kimlik):
    h = MinHeap()
    for x in liste:
        h.push(key(x), x)
    return [h.pop()[1] for _ in range(len(h))]


def insertion_sort(liste, key=_kimlik):
    a = list(liste)
    for i in range(1, len(a)):
        x, j = a[i], i - 1
        while j >= 0 and key(x) < key(a[j]):
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = x
    return a
