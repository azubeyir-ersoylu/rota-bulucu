"""folium ile harita çizimi (sadece görselleştirme için)."""
import folium

from .graf import Edge

RENKLER = {"M1A": "#e3051b", "M2": "#009640", "M4": "#e6007e", "M5": "#662d91", "M6": "#c9a66b",
           "MARMARAY": "#7a7a7a", "T1": "#0072bc", "F1": "#8dc63f", "METROBUS": "#f39200",
           "VAPUR": "#00a0dc"}


def bos_harita(merkez=(41.02, 29.02), zoom=12):
    """Altlıklar: API anahtarı ve Referer istemeyen Esri katmanları (dosya çift tıklanınca da çalışır)."""
    h = folium.Map(location=list(merkez), zoom_start=zoom, tiles=None)
    folium.TileLayer(
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
        attr="Tiles &copy; Esri", name="Sokak haritası", max_zoom=19).add_to(h)
    folium.TileLayer(
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Tiles &copy; Esri", name="Uydu görüntüsü", max_zoom=19).add_to(h)
    folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(h)
    return h


def ag_ciz(g, h, soluk=False):
    """Tüm ağı çizer. soluk=True ise rota çiziminde arka plan olarak kullanılır."""
    katman = folium.FeatureGroup(name="Toplu taşıma ağı")
    cizilen = set()
    for n in g.nodes():
        for e in g.neighbors(n.id):
            anahtar = tuple(sorted((n.id, e.to)))
            if anahtar in cizilen:
                continue
            cizilen.add(anahtar)
            m = g.node(e.to)
            if e.kind == Edge.RIDE:
                folium.PolyLine([(n.lat, n.lon), (m.lat, m.lon)], color=RENKLER.get(e.line, "black"),
                                weight=3 if soluk else 5, opacity=0.35 if soluk else 0.9,
                                dash_array="8" if e.line == "VAPUR" else None,
                                tooltip=f"{e.line}: {n.name} - {m.name} ({e.weight:.1f} dk)").add_to(katman)
            elif not soluk:
                folium.PolyLine([(n.lat, n.lon), (m.lat, m.lon)], color="black", weight=1, dash_array="3",
                                tooltip=f"Yürüme: {n.name} - {m.name} ({e.weight:.1f} dk)").add_to(katman)
    for n in g.nodes():
        folium.CircleMarker((n.lat, n.lon), radius=3 if soluk else 4, color=RENKLER.get(n.line, "black"),
                            fill=True, fill_color="white", fill_opacity=1, opacity=0.5 if soluk else 1,
                            tooltip=f"{n.name} ({n.line})").add_to(katman)
    katman.add_to(h)


def rota_ciz(g, rotalar, dosya):
    """Bir veya birden çok rotayı (ilk rota kalın, diğerleri ince) haritaya çizer."""
    ilk = rotalar[0]
    a, z = g.node(ilk.dugumler[0]), g.node(ilk.dugumler[-1])
    h = bos_harita(((a.lat + z.lat) / 2, (a.lon + z.lon) / 2), 12)
    ag_ciz(g, h, soluk=True)
    for sira, r in reversed(list(enumerate(rotalar))):
        ad = f"{sira + 1}. {r.algoritma}: {r.toplam_sure:.0f} dk, {r.aktarma_sayisi} aktarma"
        katman = folium.FeatureGroup(name=ad, show=True)
        for b in r.bacaklar:
            pts = [(g.node(i).lat, g.node(i).lon) for i in b.dugumler]
            if b.tur == "yuru":
                folium.PolyLine(pts, color="black", weight=4, dash_array="4 6",
                                tooltip=f"Yürü ~{b.sure:.0f} dk").add_to(katman)
            else:
                folium.PolyLine(pts, color=RENKLER.get(b.hat, "black"), weight=9 if sira == 0 else 5,
                                opacity=1 if sira == 0 else 0.7,
                                tooltip=f"{ad}<br>{b.hat}: {g.node(b.dugumler[0]).name} → "
                                        f"{g.node(b.dugumler[-1]).name} (~{b.sure:.0f} dk)").add_to(katman)
        katman.add_to(h)
    folium.Marker((a.lat, a.lon), tooltip=f"Başlangıç: {a.name}", icon=folium.Icon(color="green", icon="play")).add_to(h)
    folium.Marker((z.lat, z.lon), tooltip=f"Varış: {z.name}", icon=folium.Icon(color="red", icon="flag")).add_to(h)
    tarif = ilk.tarif().replace("\n", "<br>")
    folium.Marker((z.lat, z.lon), icon=folium.DivIcon(html=""),
                  popup=folium.Popup(f"<b>{ilk.toplam_sure:.0f} dk</b><br>{tarif}", max_width=450)).add_to(h)
    folium.LayerControl(collapsed=False).add_to(h)
    h.fit_bounds([[min(g.node(i).lat for r in rotalar for i in r.dugumler), min(g.node(i).lon for r in rotalar for i in r.dugumler)],
                  [max(g.node(i).lat for r in rotalar for i in r.dugumler), max(g.node(i).lon for r in rotalar for i in r.dugumler)]],
                 padding=(40, 40))
    h.save(dosya)
    return dosya
