"""MinHeap (ikili yığın) ve Deque (çift yönlü kuyruk). heapq ve collections.deque kullanılmadı."""


class MinHeap:
    """Dizide tutulan ikili min-yığın. i. elemanın çocukları 2i+1 ve 2i+2, ebeveyni (i-1)//2.

    push ve pop O(log n), peek O(1).
    Öncelikler eşitse eklenme sırasına bakılıyor (sayaç), böylece sonuç her seferinde aynı çıkıyor.
    """

    def __init__(self):
        self._a = []      # her eleman: (öncelik, sıra_no, veri)
        self._sayac = 0

    def __len__(self):
        return len(self._a)

    def is_empty(self):
        return not self._a

    def push(self, priority, item):
        self._a.append((priority, self._sayac, item))
        self._sayac += 1
        self._sift_up(len(self._a) - 1)

    def peek(self):
        if not self._a:
            raise IndexError("Boş yığın")
        p, _, item = self._a[0]
        return p, item

    def pop(self):
        if not self._a:
            raise IndexError("Boş yığın")
        son = self._a.pop()
        if not self._a:
            return son[0], son[2]
        kok = self._a[0]
        self._a[0] = son
        self._sift_down(0)
        return kok[0], kok[2]

    def _less(self, i, j):
        a, b = self._a[i], self._a[j]
        return (a[0], a[1]) < (b[0], b[1])

    def _sift_up(self, i):
        while i > 0:
            ebeveyn = (i - 1) // 2
            if self._less(i, ebeveyn):
                self._a[i], self._a[ebeveyn] = self._a[ebeveyn], self._a[i]
                i = ebeveyn
            else:
                break

    def _sift_down(self, i):
        n = len(self._a)
        while True:
            sol, sag, en_kucuk = 2 * i + 1, 2 * i + 2, i
            if sol < n and self._less(sol, en_kucuk):
                en_kucuk = sol
            if sag < n and self._less(sag, en_kucuk):
                en_kucuk = sag
            if en_kucuk == i:
                return
            self._a[i], self._a[en_kucuk] = self._a[en_kucuk], self._a[i]
            i = en_kucuk


class _DNode:
    __slots__ = ("val", "prev", "next")

    def __init__(self, val):
        self.val, self.prev, self.next = val, None, None


class Deque:
    """Çift yönlü bağlı listeyle kuyruk, iki uçta da ekleme/çıkarma O(1).
    BFS'te normal kuyruk olarak, 0-1 BFS'te başa ekleme için kullanılıyor."""

    def __init__(self):
        self._bas = self._son = None
        self._n = 0

    def __len__(self):
        return self._n

    def is_empty(self):
        return self._n == 0

    def push_back(self, val):
        d = _DNode(val)
        if self._son is None:
            self._bas = self._son = d
        else:
            d.prev, self._son.next, self._son = self._son, d, d
        self._n += 1

    def push_front(self, val):
        d = _DNode(val)
        if self._bas is None:
            self._bas = self._son = d
        else:
            d.next, self._bas.prev, self._bas = self._bas, d, d
        self._n += 1

    def pop_front(self):
        if self._bas is None:
            raise IndexError("Boş kuyruk")
        d = self._bas
        self._bas = d.next
        if self._bas is None:
            self._son = None
        else:
            self._bas.prev = None
        self._n -= 1
        return d.val
