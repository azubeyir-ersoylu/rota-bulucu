"""Rota sonucu: düğüm listesini okunabilir 'bacaklara' (aynı hatta kesintisiz yolculuk) çevirir."""

from .graf import Edge


class Bacak:
    """Rotanın tek bir parçası: bir hatla yolculuk ya da yürüyerek aktarma."""

    __slots__ = ("tur", "hat", "dugumler", "sure")

    def __init__(self, tur, hat, dugumler, sure):
        self.tur, self.hat, self.dugumler, self.sure = tur, hat, dugumler, sure

    def __repr__(self):
        return f"Bacak({self.tur}, {self.hat}, {self.dugumler[0]}->{self.dugumler[-1]}, {self.sure:.1f} dk)"


class Rota:
    def __init__(self, graf, dugumler, algoritma, ziyaret_edilen, sure_ms):
        self.graf = graf
        self.dugumler = dugumler            # düğüm id listesi
        self.algoritma = algoritma
        self.ziyaret_edilen = ziyaret_edilen  # algoritmanın kuyruktan çıkardığı düğüm sayısı
        self.sure_ms = sure_ms              # algoritmanın çalışma süresi (milisaniye)
        self.acilan = []                    # düğümlerin kuyruktan çıkış sırası (görselleştirme için)
        self.bacaklar = self._bacaklara_bol()
        # ilk araca binmeden önce ortalama bekleme (sefer aralığı / 2)
        self.ilk_bekleme = graf.ilk_bekleme(dugumler[0]) if self.bacaklar and self.bacaklar[0].tur == "yolculuk" else 0.0

    def _kenar(self, u, v):
        # paralel kenar varsa en hızlısı (ör. iki iskele arası tek sefer olsa da genel çözüm)
        en_iyi = None
        for e in self.graf.neighbors(u):
            if e.to == v and (en_iyi is None or e.weight < en_iyi.weight):
                en_iyi = e
        if en_iyi is None:
            raise ValueError(f"Rotada olmayan kenar: {u} -> {v}")
        return en_iyi

    def _bacaklara_bol(self):
        bacaklar = []
        for u, v in zip(self.dugumler, self.dugumler[1:]):
            e = self._kenar(u, v)
            tur = "yuru" if e.kind == Edge.TRANSFER else "yolculuk"
            hat = e.line
            son = bacaklar[-1] if bacaklar else None
            if son and son.tur == tur == "yolculuk" and son.hat == hat:
                son.dugumler.append(v)
                son.sure += e.weight
            else:
                bacaklar.append(Bacak(tur, hat, [u, v], e.weight))
        return bacaklar

    @property
    def toplam_sure(self):
        return self.ilk_bekleme + sum(b.sure for b in self.bacaklar)

    @property
    def aktarma_sayisi(self):
        """Biniş sayısı - 1: kaç kez araç değiştirildiği (yürüyüşler sayılmaz)."""
        binis = sum(1 for b in self.bacaklar if b.tur == "yolculuk")
        return max(0, binis - 1)

    @property
    def durak_sayisi(self):
        return sum(len(b.dugumler) - 1 for b in self.bacaklar if b.tur == "yolculuk")

    def imza(self):
        """İki rotanın 'aynı' olup olmadığını anlamak için: binilen hat ve iniş/biniş noktaları."""
        return tuple((b.hat, b.dugumler[0], b.dugumler[-1]) for b in self.bacaklar if b.tur == "yolculuk")

    def tarif(self):
        g = self.graf
        satirlar = []
        if self.ilk_bekleme:
            satirlar.append(f"  İlk araç için ortalama bekleme  ~{self.ilk_bekleme:.1f} dk")
        for b in self.bacaklar:
            a, z = g.node(b.dugumler[0]), g.node(b.dugumler[-1])
            if b.tur == "yuru":
                satirlar.append(f"  Yürü / aktarma: {a.name} ({a.line}) -> {z.name} ({z.line})  ~{b.sure:.0f} dk")
            else:
                n = len(b.dugumler) - 1
                satirlar.append(f"  {b.hat:<9} {a.name} -> {z.name}  ({n} durak, ~{b.sure:.0f} dk)")
        return "\n".join(satirlar)

    def __repr__(self):
        return (f"Rota({self.algoritma}: {self.toplam_sure:.1f} dk, {self.aktarma_sayisi} aktarma, "
                f"{self.durak_sayisi} durak)")
