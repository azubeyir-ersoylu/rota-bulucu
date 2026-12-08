import json, sys
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
ne = shape(json.load(open(sys.argv[1]))['geometry'])
ilce = [shape(f['geometry']).buffer(0) for f in json.load(open(sys.argv[2]))['features']]
ist = unary_union(ilce)
# İstanbul sınırının biraz dışında da kaba NE kıyısını kullanma (sınırdaki kayma görünmesin)
kara = unary_union([ne.difference(ist.buffer(0.01)), ist]).simplify(0.00012, preserve_topology=True)
def yuvarla(o):
    if isinstance(o, (list, tuple)):
        if o and isinstance(o[0], float): return [round(o[0], 5), round(o[1], 5)]
        return [yuvarla(x) for x in o]
    return o
from shapely.geometry import MultiPolygon, Polygon
parcalar = [p for p in getattr(kara, 'geoms', [kara]) if isinstance(p, (Polygon, MultiPolygon))]
duz = []
for p in parcalar: duz += list(getattr(p, 'geoms', [p]))
kara = MultiPolygon([p for p in duz if p.area > 1e-7])
g = mapping(kara); g = {'type': g['type'], 'coordinates': yuvarla(g['coordinates'])}
out = {'type': 'Feature', 'properties': {'kaynak': 'İstanbul içi: OpenStreetMap ilçe sınırları (ODbL); dışı: Natural Earth 1:10m'}, 'geometry': g}
s = json.dumps(out, separators=(',', ':')); open(sys.argv[3], 'w').write(s); print(len(s)//1024, 'KB', g['type'])
