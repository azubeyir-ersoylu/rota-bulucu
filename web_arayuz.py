"""Rota Bulucu web arayüzü.

Çalıştırma:   python web_arayuz.py        (tarayıcı kendiliğinden açılır: http://127.0.0.1:8000)

Ek kütüphane gerekmiyor, sunucu http.server ile yazıldı. Rotalar sunucuda hesaplanıyor,
web/index.html sonucu Leaflet haritasında gösteriyor.

API:
  GET /api/ag                         -> tüm duraklar ve bağlantılar
  GET /api/oneri?q=kadi               -> Trie ile durak adı önerileri
  GET /api/rota?bas=..&var=..&sirala=sure|aktarma|durak
                                      -> en hızlı rota, 4 algoritmanın karşılaştırması, alternatifler
"""
import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from rota_bulucu.api import api_ag, api_rota, cagir  # noqa: F401  (testler api_ag/api_rota kullanıyor)

KLASOR = os.path.dirname(os.path.abspath(__file__))


class Isleyici(BaseHTTPRequestHandler):
    def _gonder(self, kod, govde, tip="application/json; charset=utf-8"):
        if not isinstance(govde, bytes):
            govde = json.dumps(govde, ensure_ascii=False).encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", tip)
        self.send_header("Content-Length", str(len(govde)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(govde)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path in ("/", "/index.html"):
                with open(os.path.join(KLASOR, "web", "index.html"), "rb") as f:
                    self._gonder(200, f.read(), "text/html; charset=utf-8")
            elif u.path.startswith("/api/"):
                kod, govde = cagir(u.path, q)
                self._gonder(kod, govde)
            else:
                self._statik(u.path)
        except Exception as e:   # sunucu çökmesin, hata sayfada görünsün
            self._gonder(500, {"hata": f"Sunucu hatası: {e}"})

    TIPLER = {".js": "application/javascript", ".css": "text/css", ".png": "image/png",
              ".html": "text/html; charset=utf-8", ".svg": "image/svg+xml"}

    def _statik(self, yol):
        """web/ klasöründeki dosyaları sunar (Leaflet). Klasör dışına çıkmaya izin vermez."""
        kok = os.path.realpath(os.path.join(KLASOR, "web"))
        tam = os.path.realpath(os.path.join(kok, yol.lstrip("/")))
        if not tam.startswith(kok + os.sep) or not os.path.isfile(tam):
            self._gonder(404, {"hata": "Bulunamadı"})
            return
        with open(tam, "rb") as f:
            self._gonder(200, f.read(), self.TIPLER.get(os.path.splitext(tam)[1], "application/octet-stream"))

    def log_message(self, fmt, *args):
        pass   # konsolu her istekte doldurmasın


def main():
    sayilar = [a for a in sys.argv[1:] if a.isdigit()]
    port = int(sayilar[0]) if sayilar else 8000
    for p in range(port, port + 20):
        try:
            sunucu = ThreadingHTTPServer(("127.0.0.1", p), Isleyici)
            break
        except OSError:
            continue
    else:
        raise SystemExit("Boş port bulunamadı")
    adres = f"http://127.0.0.1:{sunucu.server_port}"
    print(f"Rota Bulucu çalışıyor: {adres}   (kapatmak için Ctrl+C)")
    if "--tarayici-acma" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(adres)).start()
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        print("\nKapatıldı.")


if __name__ == "__main__":
    main()
