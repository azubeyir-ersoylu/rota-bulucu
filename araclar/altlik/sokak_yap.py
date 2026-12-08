import json, math, sys
YOL, ILCE, CIKTI = sys.argv[1:4]
TOL = float(sys.argv[4]) if len(sys.argv) > 4 else 12
def proj(lon, lat): return (lon*111320*math.cos(math.radians(41.0)), lat*110540)
def dp(pts, tol):
    if len(pts) < 3: return pts
    P=[proj(*p) for p in pts]; keep=[False]*len(P); keep[0]=keep[-1]=True; st=[(0,len(P)-1)]
    while st:
        a,b=st.pop(); ax,ay=P[a]; bx,by=P[b]; dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy) or 1e-9
        best,bi=0,None
        for i in range(a+1,b):
            px,py=P[i]; d=abs(dy*px-dx*py+bx*ay-by*ax)/L if L>1e-6 else math.hypot(px-ax,py-ay)
            if d>best: best,bi=d,i
        if best>tol: keep[bi]=True; st+= [(a,bi),(bi,b)]
    return [p for p,k in zip(pts,keep) if k]
def r(p): return [round(p[0],5), round(p[1],5)]
yol=json.load(open(YOL))['features']
siniflar={'motorway':'otoyol','trunk':'anayol','primary':'birincil','secondary':'ikincil'}
ozellik=[]
for f in yol:
    h=f['properties'].get('highway')
    if h not in siniflar: continue
    c=dp(f['geometry']['coordinates'], TOL)
    if len(c)<2: continue
    props={'s':siniflar[h]}
    if f['properties'].get('name') and h!='secondary': props['ad']=f['properties']['name']
    ozellik.append({'type':'Feature','properties':props,'geometry':{'type':'LineString','coordinates':[r(p) for p in c]}})
# ilçeler: sınır + etiket noktası
ilce=json.load(open(ILCE))['features']
for f in ilce:
    g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    yeni=[]; enb=None
    for poly in polys:
        rings=[[r(p) for p in dp(ring, TOL*3)] for ring in poly[:1]]
        if len(rings[0])>=4: yeni.append(rings)
        a=abs(sum(x1*y2-x2*y1 for (x1,y1),(x2,y2) in zip(poly[0],poly[0][1:])))
        if enb is None or a>enb[0]: enb=(a,poly[0])
    ring=enb[1]; cx=sum(p[0] for p in ring)/len(ring); cy=sum(p[1] for p in ring)/len(ring)
    ad=f['properties']['address'].get('town') or f['properties']['display_name'].split(',')[0]
    ozellik.append({'type':'Feature','properties':{'s':'ilce','ad':ad,'etiket':r((cx,cy))},
                    'geometry':{'type':'MultiPolygon','coordinates':yeni}})
out={'type':'FeatureCollection','kaynak':'© OpenStreetMap katkıcıları (ODbL). Yollar: 2025-03 Overpass çıkışı; ilçe sınırları: OSM.','features':ozellik}
s=json.dumps(out,ensure_ascii=False,separators=(',',':'))
open(CIKTI,'w').write(s); print(len(ozellik), len(s)//1024,'KB')
