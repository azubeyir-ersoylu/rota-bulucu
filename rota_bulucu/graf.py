"""Ağırlıklı graf (komşuluk listesi).

Ağda ~200 düğüm var ama her durağın 2-4 komşusu var, yani graf seyrek. Matris kullansaydık
200*200 = 40.000 hücrenin çoğu boş kalırdı. Liste O(V + E) yer tutuyor ve komşuları
O(derece) sürede veriyor, algoritmalar için de bu yeterli.
"""


class Node:
    """Graf düğümü: bir hattın bir durağı (ör. 'M2:Taksim') veya bir iskele."""

    __slots__ = ("id", "name", "line", "lat", "lon")

    def __init__(self, node_id, name, line, lat, lon):
        self.id = node_id      # benzersiz anahtar, ör. "M2:Taksim"
        self.name = name       # kullanıcıya gösterilen ad, ör. "Taksim"
        self.line = line       # hat kodu, ör. "M2" (iskeleler için "VAPUR")
        self.lat = lat         # enlem
        self.lon = lon         # boylam

    def __repr__(self):
        return f"Node({self.id!r})"


class Edge:
    """Yönlü kenar. weight = dakika cinsinden yolculuk süresi."""

    __slots__ = ("to", "weight", "kind", "line")

    # kenar türleri
    RIDE = "yolculuk"   # aynı hat üzerinde iki ardışık durak
    TRANSFER = "aktarma"  # farklı hatlar arası yürüyerek geçiş

    def __init__(self, to, weight, kind, line=None):
        self.to = to
        self.weight = weight
        self.kind = kind
        self.line = line

    def __repr__(self):
        return f"Edge(->{self.to!r}, {self.weight:.1f} dk, {self.kind})"


class Graph:
    """Komşuluk listesi: her düğüm id'si -> o düğümden çıkan kenarların listesi."""

    def __init__(self):
        self._nodes = {}   # id -> Node
        self._adj = {}     # id -> [Edge, ...]
        self._by_name = {}  # durak adı -> [id, ...] (aynı adlı farklı hat durakları)
        self._edge_count = 0
        self.max_hiz_kmsa = None  # veri yüklenirken doldurulur (A* için)
        self.bekleme_dk = {}      # hat kodu -> ilk binişte beklenen süre (sefer aralığı / 2)

    # --- ekleme işlemleri ---
    def add_node(self, node):
        if node.id in self._nodes:
            raise ValueError(f"Düğüm zaten var: {node.id}")
        self._nodes[node.id] = node
        self._adj[node.id] = []
        self._by_name.setdefault(node.name, []).append(node.id)

    def add_edge(self, u, v, weight, kind, line=None, bidirectional=True):
        """u -> v kenarı ekler (varsayılan olarak v -> u da eklenir). O(1)."""
        if u not in self._nodes or v not in self._nodes:
            raise KeyError(f"Bilinmeyen düğüm: {u} veya {v}")
        if weight < 0:
            raise ValueError("Dijkstra negatif ağırlıkla çalışmaz")
        self._adj[u].append(Edge(v, weight, kind, line))
        self._edge_count += 1
        if bidirectional:
            self._adj[v].append(Edge(u, weight, kind, line))
            self._edge_count += 1

    # --- sorgular ---
    def node(self, node_id):
        return self._nodes[node_id]

    def nodes(self):
        return self._nodes.values()

    def neighbors(self, node_id):
        """Düğümden çıkan kenarlar. O(1) erişim, O(derece) gezinme."""
        return self._adj[node_id]

    def nodes_named(self, name):
        """Aynı adı taşıyan tüm düğümler (ör. 'Yenikapı' -> M1A, M2, MARMARAY)."""
        return list(self._by_name.get(name, []))

    def station_names(self):
        return list(self._by_name.keys())

    def ilk_bekleme(self, node_id):
        """Bu düğümden yolculuğa başlayan yolcunun aracı beklerken geçireceği ortalama süre (dk)."""
        return self.bekleme_dk.get(self._nodes[node_id].line, 0.0)

    def has_node(self, node_id):
        return node_id in self._nodes

    def node_count(self):
        return len(self._nodes)

    def edge_count(self):
        """Yönlü kenar sayısı (çift yönlü bağlantı 2 sayılır)."""
        return self._edge_count

    def __contains__(self, node_id):
        return node_id in self._nodes

    def __repr__(self):
        return f"Graph({self.node_count()} düğüm, {self.edge_count()} yönlü kenar)"
