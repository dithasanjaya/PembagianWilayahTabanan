"""Membangun index.html (peta interaktif) dari data/desa_wilayah.geojson.

Pemakaian:  python scripts/build_peta.py
Kebutuhan:  pip install geopandas shapely networkx
"""
import json
from pathlib import Path

import geopandas as gpd
import networkx as nx
import shapely
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "desa_wilayah.geojson"
TPL = ROOT / "scripts" / "peta_template.html"
OUT = ROOT / "index.html"

SIMPLIFY_M = 20          # toleransi penyederhanaan batas (meter), menjaga batas bersama antar desa
VERSI = {"E": "wil_eksisting", "A": "wil_versi_a", "B": "wil_versi_b"}
WIL = ["I", "II", "III", "IV", "V"]
# Peluang deviasi rutin > 10% dari simulasi 5.000 kali (lihat README)
RISK = {"E": 100, "A": 27, "B": 55}

g = gpd.read_file(SRC)
if g.crs is None or g.crs.to_epsg() != 23837:
    g = g.set_crs(23837, allow_override=True) if g.crs is None else g.to_crs(23837)
g = g.sort_values(["kecamatan", "desa"]).reset_index(drop=True)
geom = shapely.coverage_simplify(g.geometry.values, SIMPLIFY_M)

minx, miny, maxx, maxy = g.total_bounds
PAD, W = 300, 1000.0
S = W / (maxx - minx + 2 * PAD)
H = (maxy - miny + 2 * PAD) * S

def tr(x, y):
    return round((x - minx + PAD) * S, 1), round((maxy - y + PAD) * S, 1)

def path(gm):
    polys = [gm] if isinstance(gm, Polygon) else list(gm.geoms)
    out = []
    for p in polys:
        for ring in [p.exterior] + list(p.interiors):
            out.append("M" + "L".join("%s,%s" % tr(c[0], c[1]) for c in ring.coords) + "Z")
    return "".join(out)

# kelompok desa terpisah per wilayah (berdasarkan ketetanggaan poligon)
tree = shapely.STRtree(g.geometry.values)
G = nx.Graph(); G.add_nodes_from(range(len(g)))
for i, p in enumerate(g.geometry.values):
    for j in tree.query(p, predicate="intersects"):
        if j > i and p.intersection(g.geometry.values[j]).length > 1:
            G.add_edge(i, j)
frag = {v: {w: nx.number_connected_components(G.subgraph(g.index[g[c] == w])) for w in WIL} for v, c in VERSI.items()}

kec = []
for kn, idx in g.groupby("kecamatan").groups.items():
    u = shapely.coverage_union_all(geom[list(idx)])
    p = u.representative_point(); x, y = tr(p.x, p.y)
    kec.append(dict(n=kn, d=path(u), x=x, y=y))

desa = []
for i, r in g.iterrows():
    p = r.geometry.representative_point(); x, y = tr(p.x, p.y)
    desa.append(dict(n=r.desa, k=r.kecamatan, E=r.wil_eksisting, A=r.wil_versi_a, B=r.wil_versi_b,
                     r=int(r.rutin_2025), kw=int(r.kw456_2025), pr=int(r.prasertel_2025),
                     l=round(float(r.luas_tabel_ha), 2), lg=round(r.geometry.area / 1e4, 1),
                     m=int(r.masalah_2015_2025), ib=int(r.ibwk), ibl=int(r.ibwk_file_awal),
                     d=path(geom[i]), x=x, y=y))

data = dict(vb=[W, round(H, 1)], kec=kec, desa=desa, out=path(shapely.coverage_union_all(geom)),
            meta=dict(frag=frag, risk=RISK))
html = TPL.read_text(encoding="utf-8").replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
OUT.write_text(html, encoding="utf-8")
print(f"{OUT.name}: {len(html)//1024} KB · kelompok desa {frag}")
