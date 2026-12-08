"""İnternet sürümünün dosyalarını hazırlar (Claude artifact olarak yayınlanan klasör).

Kullanım:  python yayin_hazirla.py <pyodide_klasoru> <cikis_klasoru>
  pyodide_klasoru: npm'deki pyodide@0.29.5 paketinin içi (pyodide.js, pyodide.asm.js, pyodide.asm.wasm,
                   pyodide-lock.json, python_stdlib.zip)

Notlar:
  - Yayın sunucusu .py ve .zip dosyalarını sunmuyor. Bu yüzden Python kaynakları tek bir JSON'a,
    standart kütüphane arşivi de base64 metne çevriliyor; sayfa bunları tarayıcıda geri açıyor.
  - Aynı web/index.html dosyası iki modda çalışır: 127.0.0.1'de Python sunucusuna, başka yerde Pyodide'a bağlanır.
"""
import base64
import json
import os
import shutil
import sys

KAYNAKLAR = ["rota_bulucu/__init__.py", "rota_bulucu/graf.py", "rota_bulucu/yapilar.py", "rota_bulucu/siralama.py",
             "rota_bulucu/trie.py", "rota_bulucu/rota.py", "rota_bulucu/veri_yukle.py", "rota_bulucu/algoritmalar.py",
             "rota_bulucu/api.py", "data/istanbul_ag.json"]


def main(pyodide, cikis):
    kok = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(cikis, "leaflet"), exist_ok=True)
    os.makedirs(os.path.join(cikis, "pyodide"), exist_ok=True)
    for ad in ("index.html", "kara.json", "sokak.json"):
        shutil.copy(os.path.join(kok, "web", ad), cikis)
    for ad in ("leaflet.js", "leaflet.css"):
        shutil.copy(os.path.join(kok, "web", "leaflet", ad), os.path.join(cikis, "leaflet"))
    kaynak = {}
    for yol in KAYNAKLAR:
        with open(os.path.join(kok, yol), encoding="utf-8") as f:
            kaynak[yol] = f.read()
    with open(os.path.join(cikis, "python_kaynak.json"), "w", encoding="utf-8") as f:
        json.dump(kaynak, f, ensure_ascii=False)
    for ad in ("pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "pyodide-lock.json"):
        shutil.copy(os.path.join(pyodide, ad), os.path.join(cikis, "pyodide"))
    with open(os.path.join(pyodide, "python_stdlib.zip"), "rb") as f, \
            open(os.path.join(cikis, "pyodide", "python_stdlib.b64.txt"), "w") as g:
        g.write(base64.b64encode(f.read()).decode())
    print("Hazır:", cikis)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
