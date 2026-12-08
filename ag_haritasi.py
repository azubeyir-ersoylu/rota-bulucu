"""Bütün ağı haritaya çizer -> ag_haritasi.html
Çalıştırma: pip install folium, sonra python ag_haritasi.py"""
import folium

from rota_bulucu.harita import ag_ciz, bos_harita
from rota_bulucu.veri_yukle import load_graph


def main():
    g = load_graph()
    h = bos_harita()
    ag_ciz(g, h)
    folium.LayerControl(collapsed=False).add_to(h)
    h.save("ag_haritasi.html")
    print(f"{g} -> ag_haritasi.html")


if __name__ == "__main__":
    main()
