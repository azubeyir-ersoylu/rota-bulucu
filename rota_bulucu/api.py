"""Web arayüzünün API'si. web_arayuz.py sunucusu ve internet sürümü (Pyodide) bu modülü çağırıyor,
yani iki durumda da hesap aynı Python koduyla yapılıyor.
"""
import json

from .algoritmalar import (RotaBulunamadi, a_yildiz, alternatif_rotalar, bfs_en_az_aktarma, bfs_en_az_durak,
                           dijkstra)
from .graf import Edge
from .siralama import merge_sort
from .trie import Trie
from .veri_yukle import load_graph

GRAF = load_graph()
TRIE = Trie()
for _ad in GRAF.station_names():
    TRIE.insert(_ad)

SIRALAMA_OLCUTU = {
    "sure": lambda r: (r.toplam_sure, r.aktarma_sayisi),
    "aktarma": lambda r: (r.aktarma_sayisi, r.toplam_sure),
    "durak": lambda r: (r.durak_sayisi, r.toplam_sure),
}


def rota_json(r, acilan=False):
    g = GRAF
    d = {
        "algoritma": r.algoritma,
        "sure_dk": round(r.toplam_sure, 1),
        "ilk_bekleme_dk": round(r.ilk_bekleme, 1),
        "aktarma": r.aktarma_sayisi,
        "durak": r.durak_sayisi,
        "acilan_dugum": r.ziyaret_edilen,
        "calisma_ms": round(r.sure_ms, 3),
        "bacaklar": [{
            "tur": b.tur,
            "hat": b.hat,
            "sure_dk": round(b.sure, 1),
            "duraklar": [{"id": i, "ad": g.node(i).name, "hat": g.node(i).line,
                          "lat": g.node(i).lat, "lon": g.node(i).lon} for i in b.dugumler],
        } for b in r.bacaklar],
    }
    if acilan:
        d["acilan"] = r.acilan
    return d


def api_ag():
    g = GRAF
    dugumler = [{"id": n.id, "ad": n.name, "hat": n.line, "lat": n.lat, "lon": n.lon} for n in g.nodes()]
    kenarlar, gorulen = [], set()
    for n in g.nodes():
        for e in g.neighbors(n.id):
            k = tuple(sorted((n.id, e.to)))
            if k not in gorulen:
                gorulen.add(k)
                kenarlar.append({"a": n.id, "b": e.to, "tur": "yuru" if e.kind == Edge.TRANSFER else "yolculuk",
                                 "hat": e.line, "sure_dk": round(e.weight, 1)})
    return {"dugumler": dugumler, "kenarlar": kenarlar,
            "ozet": {"dugum": g.node_count(), "yonlu_kenar": g.edge_count()},
            "bekleme_dk": g.bekleme_dk}


def api_oneri(q):
    return {"oneriler": TRIE.starts_with(q, limit=8)}


def api_rota(bas, var, sirala="sure"):
    if sirala not in SIRALAMA_OLCUTU:
        sirala = "sure"
    if bas == var:
        return 400, {"hata": "Başlangıç ve varış aynı durak."}
    for ad in (bas, var):
        if not GRAF.nodes_named(ad):
            return 404, {"hata": f"Böyle bir durak yok: {ad}"}
    try:
        karsilastirma = [rota_json(f(GRAF, bas, var), acilan=True)
                         for f in (dijkstra, a_yildiz, bfs_en_az_durak, bfs_en_az_aktarma)]
        alternatifler = merge_sort(alternatif_rotalar(GRAF, bas, var, k=4), key=SIRALAMA_OLCUTU[sirala])
    except RotaBulunamadi as e:
        return 404, {"hata": str(e)}
    return 200, {"bas": bas, "var": var, "sirala": sirala,
                 "en_hizli": karsilastirma[0],
                 "karsilastirma": karsilastirma,
                 "alternatifler": [rota_json(r) for r in alternatifler]}


def cagir(yol, sorgu):
    """Tek giriş noktası: (HTTP kodu, gövde) döndürür. sorgu = {"q": ..., "bas": ..., ...}"""
    if yol == "/api/ag":
        return 200, api_ag()
    if yol == "/api/oneri":
        return 200, api_oneri(sorgu.get("q", ""))
    if yol == "/api/rota":
        return api_rota(sorgu.get("bas", ""), sorgu.get("var", ""), sorgu.get("sirala", "sure"))
    return 404, {"hata": "Bulunamadı"}


def cagir_json(yol, sorgu_json):
    """Tarayıcıdaki (Pyodide) sürüm için: JSON metni alır, JSON metni döndürür."""
    kod, govde = cagir(yol, json.loads(sorgu_json))
    return json.dumps({"kod": kod, "govde": govde}, ensure_ascii=False)
