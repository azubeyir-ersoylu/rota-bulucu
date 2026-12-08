"""data/istanbul_ag.json'dan grafı kurar.

Kenar süreleri (dk):
  yolculuk = mesafe * kıvrım katsayısı / hız * 60 + durakta bekleme
  aktarma  = mesafe * 1.3 / yürüme hızı * 60 + aktarma cezası + binilecek hattın sefer aralığı / 2
İlk binişte de sefer aralığının yarısı kadar bekleniyor (graf.ilk_bekleme).
Hızlar ve katsayılar JSON dosyasında.
"""

import json
import math
import os

from .graf import Edge, Graph, Node

VARSAYILAN_VERI = os.path.join(os.path.dirname(__file__), "..", "data", "istanbul_ag.json")
DUNYA_YARICAPI_M = 6_371_000


def haversine_m(lat1, lon1, lat2, lon2):
    """İki koordinat arası kuş uçuşu mesafe (metre). A* da bunu kullanıyor."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * DUNYA_YARICAPI_M * math.asin(math.sqrt(a))


def _ride_minutes(dist_m, kind_params, curve):
    return (dist_m * curve / 1000) / kind_params["hiz_kmsa"] * 60 + kind_params["durak_bekleme_dk"]


def _walk_minutes(dist_m, walk):
    return (dist_m * walk["kivrim_katsayisi"] / 1000) / walk["hiz_kmsa"] * 60 + walk["aktarma_cezasi_dk"]


def load_graph(path=VARSAYILAN_VERI):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    g = Graph()
    kinds = data["hat_turleri"]
    # A* sezgiseli için: ağdaki en hızlı ulaşım türünün hızı
    g.max_hiz_kmsa = max(k["hiz_kmsa"] for k in kinds.values())
    curve = data["hat_kivrim_katsayisi"]
    walk = data["yurume"]
    araliklar = {code: line["sefer_araligi_dk"] for code, line in data["hatlar"].items()}
    araliklar["VAPUR"] = data["vapur"]["sefer_araligi_dk"]
    g.bekleme_dk = {code: a / 2 for code, a in araliklar.items()}   # hat -> beklenen bekleme

    # 1) Hat durakları ve aynı hat üzerindeki yolculuk kenarları
    for code, line in data["hatlar"].items():
        prev = None
        for s in line["duraklar"]:
            node = Node(f"{code}:{s['ad']}", s["ad"], code, s["enlem"], s["boylam"])
            g.add_node(node)
            if prev is not None:
                d = haversine_m(prev.lat, prev.lon, node.lat, node.lon)
                g.add_edge(prev.id, node.id, _ride_minutes(d, kinds[line["tur"]], curve), Edge.RIDE, code)
            prev = node

    # 2) Vapur iskeleleri ve seferleri
    for p in data["iskeleler"]:
        g.add_node(Node(f"VAPUR:{p['ad']}", p["ad"], "VAPUR", p["enlem"], p["boylam"]))
    for a, b in data["vapur_seferleri"]:
        na, nb = g.node(f"VAPUR:{a}"), g.node(f"VAPUR:{b}")
        d = haversine_m(na.lat, na.lon, nb.lat, nb.lon)
        g.add_edge(na.id, nb.id, _ride_minutes(d, kinds["vapur"], 1.0), Edge.RIDE, "VAPUR")

    # 3) Aktarma kenarları: farklı hatlarda olup birbirine yürüme mesafesinde olan durak çiftleri.
    #    O(V^2) ama V ~ 200, bir kere ~20.000 karşılaştırma.
    #    Kenarlar yönlü: a -> b kenarına b hattının beklemesi ekleniyor, b -> a kenarına a'nınki.
    nodes = list(g.nodes())
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            a, b = nodes[i], nodes[j]
            if a.line == b.line:
                continue
            d = haversine_m(a.lat, a.lon, b.lat, b.lon)
            if d <= walk["max_mesafe_m"]:
                yuru = _walk_minutes(d, walk)
                g.add_edge(a.id, b.id, yuru + g.bekleme_dk[b.line], Edge.TRANSFER, bidirectional=False)
                g.add_edge(b.id, a.id, yuru + g.bekleme_dk[a.line], Edge.TRANSFER, bidirectional=False)

    return g
