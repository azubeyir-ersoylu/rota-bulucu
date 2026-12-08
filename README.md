# Rota Bulucu

İstanbul'da toplu taşımayla bir duraktan diğerine en iyi rotayı bulan bir Veri Yapıları dersi projesi.
Raylı sistem, metrobüs ve vapur ağı bir graf olarak modellendi. Graf, heap, deque, trie ve sıralama
algoritmaları hazır kütüphane kullanılmadan yazıldı.

İçindekiler: Dijkstra, A*, BFS, 0-1 BFS, alternatif rotalar, durak adı tamamlama, 4 sıralama algoritması,
haritalı web arayüzü ve 42 birim testi.

## Dosyalar
| Dosya | Açıklama |
|---|---|
| `data/istanbul_ag.json` | Hatlar, duraklar, sefer aralıkları, iskeleler ve hız ayarları (`veri_hazirla.py` üretir) |
| `veri_hazirla.py`, `data/kaynak/` | Ağ verisini İBB istasyon verisi ve İETT GTFS'ten üretir |
| `araclar/altlik/` | Çevrimdışı sokak haritasını (`web/sokak.json`, `web/kara.json`) üreten betikler |
| `rota_bulucu/graf.py` | `Graph`, `Node`, `Edge`: komşuluk listesiyle ağırlıklı graf |
| `rota_bulucu/veri_yukle.py` | JSON'dan grafı kurar, kenar sürelerini hesaplar |
| `rota_bulucu/yapilar.py` | `MinHeap` (ikili yığın) ve `Deque` (çift yönlü bağlı liste) |
| `rota_bulucu/algoritmalar.py` | Dijkstra, A*, BFS, 0-1 BFS, alternatif rotalar |
| `rota_bulucu/trie.py` | Durak adı tamamlama |
| `rota_bulucu/siralama.py` | Merge, quick, heap ve insertion sort |
| `rota_bulucu/rota.py` | Bulunan rotayı hatlara bölüp tarif eder |
| `rota_bulucu/api.py` | Web arayüzünün kullandığı fonksiyonlar |
| `rota_bulucu/harita.py` | folium ile harita çizimi |
| `web_arayuz.py`, `web/index.html` | Web arayüzü (sunucu ve sayfa) |
| `baslat.bat` | Windows'ta web arayüzünü açar |
| `rota_bul.py` | Komut satırı programı |
| `ag_haritasi.py` | Bütün ağı `ag_haritasi.html` dosyasına çizer |
| `testler/` | Birim testleri |

## Ağ
9 hat (M1A, M2, M4, M5, M6, Marmaray Halkalı-Gebze, T1 Kabataş-Bağcılar, F1, Metrobüs Söğütlüçeşme-Beylikdüzü)
ve 5 vapur iskelesi (Kadıköy, Karaköy, Eminönü, Üsküdar, Beşiktaş). Toplam 201 düğüm, 506 yönlü kenar,
173 farklı durak adı.

Veri kaynakları:
- İstasyon koordinatları: İBB Açık Veri Portalı, "Raylı Sistem İstasyon POI Verisi"
  (`data/kaynak/ibb_rayli_sistem_istasyonlari.geojson`). İlk sürümdeki elle girilmiş koordinatlarla
  karşılaştırınca ortanca fark ~200 m, en büyük fark ~2 km çıktı.
- Metrobüs durakları: İETT GTFS verisi, 34G seferi (`data/kaynak/metrobus_duraklar.csv`). GTFS'te uçtan uca
  sefer 122 dk olduğu için metrobüs hızı 33 km/sa alındı.
- Vapur iskeleleri açık veride yok, koordinatları yaklaşık.

Her düğüm bir hat ve bir duraktan oluşuyor (`M2:Yenikapı`, `M1A:Yenikapı` gibi). Böylece hat değiştirmek ayrı
bir aktarma kenarı oluyor ve aktarma sayısı doğrudan graftan hesaplanabiliyor.

Kenar ağırlıkları (dakika):
- Yolculuk: `mesafe × 1.15 / hat hızı + durakta bekleme` (metro 40 km/sa, Marmaray 55, metrobüs 33, tramvay 20, vapur 18)
- Aktarma: farklı hatlarda olup aralarında 700 m'den az olan duraklar için
  `mesafe × 1.3 / 4.5 km/sa + 1.5 dk + binilecek hattın sefer aralığı / 2`.
  Bu yüzden aktarma kenarları yönlü: Marmaray'dan metrobüse (1 dk aralık) geçmek, metrobüsten Marmaray'a
  (8 dk) geçmekten kısa.
- İlk biniş: başlangıçta da binilen hattın sefer aralığının yarısı kadar bekleniyor.

Sefer aralıkları (gündüz ortalaması): metro 4-6 dk, T1 5, Marmaray 8, metrobüs 1, vapur 20 dk. Metro aralıkları
varsayım; kaynaklar `data/istanbul_ag.json` içindeki `sefer_araligi_kaynak` alanında. Değerler `veri_hazirla.py`
içinden değiştirilebilir.

## Algoritmalar
| Algoritma | Ne bulur | Karmaşıklık | Veri yapısı |
|---|---|---|---|
| Dijkstra | En kısa süreli rota | O((V+E) log V) | MinHeap |
| A* | Aynı rota, daha az düğüm açarak | O((V+E) log V) | MinHeap |
| BFS | En az duraklı rota | O(V+E) | Deque |
| 0-1 BFS | En az aktarmalı rota | O(V+E) | Deque |
| Ceza yöntemi | Farklı alternatif rotalar | k × Dijkstra | MinHeap |
| Trie | Durak adı tamamlama | O(önek + sonuç) | Önek ağacı |
| Merge sort | Alternatifleri sıralama | O(n log n), kararlı | |

29.756 durak çiftinin hepsinde A* Dijkstra ile aynı süreyi buluyor ve ortalama %29 daha az düğüm açıyor
(103 yerine 73). Dijkstra'nın sonuçları testlerde Bellman-Ford ile karşılaştırılıyor.

## Web arayüzü
Windows'ta `baslat.bat` ile ya da terminalden:
```bash
python web_arayuz.py          # tarayıcı açılır: http://127.0.0.1:8000
```
Ek kütüphane gerekmiyor: sunucu `http.server` ile yazıldı, Leaflet projeyle birlikte geliyor. Rotalar sunucuda
Python koduyla hesaplanıyor, sayfa sadece sonucu gösteriyor.

- Durak adı yazınca Trie ile öneriler geliyor (ok tuşları ve Enter ile seçilir).
- Haritada durağa tıklayarak da seçilebilir: ilk tık başlangıç, ikinci tık varış.
- Algoritmalar sekmesi: 4 algoritmanın süre, aktarma, durak, açılan düğüm ve çalışma süresi; ayrıca bunların
  çubuk grafikleri. Bir satıra tıklayınca algoritmanın açtığı düğümler haritada maviden kırmızıya renkleniyor,
  "Aramayı canlandır" ile arama adım adım oynatılıyor.
- Alternatifler sekmesi: farklı rotalar, seçilen ölçüte göre merge sort ile sıralı.
- Harita altlığı katman menüsünden seçiliyor: Esri sokak ve uydu (internet gerekir) ya da çevrimdışı sokak
  haritası (OpenStreetMap ana yolları ve ilçe sınırları; internet sürümü bunu kullanıyor).
- Adres çubuğundan da açılabilir: `http://127.0.0.1:8000/?bas=Kadıköy&var=Taksim`

## Komut satırı
```bash
pip install folium                                 # sadece harita çizimi için
python rota_bul.py                                 # durak adlarını sorar ve öneri verir
python rota_bul.py kadikoy taksim --harita         # rota, karşılaştırma ve rota.html
python rota_bul.py fuar sabiha --sirala aktarma    # alternatifleri aktarma sayısına göre sırala
python ag_haritasi.py                              # bütün ağ -> ag_haritasi.html
python -m unittest discover testler                # testler
```
Örnek çıktı (`python rota_bul.py kadikoy taksim`):
```
EN HIZLI ROTA: ~39 dk, 2 aktarma
  İlk araç için ortalama bekleme  ~2.5 dk
  M4        Kadıköy -> Ayrılık Çeşmesi  (1 durak, ~3 dk)
  Yürü / aktarma: Ayrılık Çeşmesi (M4) -> Ayrılık Çeşmesi (MARMARAY)  ~6 dk
  MARMARAY  Ayrılık Çeşmesi -> Yenikapı  (3 durak, ~13 dk)
  Yürü / aktarma: Yenikapı (MARMARAY) -> Yenikapı (M2)  ~5 dk
  M2        Yenikapı -> Taksim  (4 durak, ~10 dk)
```
Algoritmalarda heapq, networkx gibi kütüphaneler kullanılmadı; folium yalnızca çizim için.

## Lisanslar
- İstasyon verisi: İBB Açık Veri Portalı. Metrobüs: İETT GTFS (İBB Açık Veri).
- Çevrimdışı harita: yollar ve ilçe sınırları © OpenStreetMap katkıcıları (ODbL); İstanbul dışındaki kıyı çizgisi
  Natural Earth (kamu malı).
