"""从 OpenStreetMap（Overpass API）导出三个园区的步行路网，存成紧凑的图结构。

输出 data/paths-<park>.json：
  {"src": 署名, "date": 抓取日期, "nodes": [[lat,lng],...], "edges": [[i,j,米],...], "stats": {...}}
保留主路网，并把 60 米内的小分量补接上（补接边标 1），保证任意两点之间都走得通。
数据 © OpenStreetMap contributors，ODbL 许可。
"""
import json, math, sys, time, urllib.parse, urllib.request, datetime, collections

PARKS = {
    "epic": (28.4350, -81.4540, 28.4460, -81.4410),
    "ioa":  (28.4670, -81.4760, 28.4750, -81.4660),
    "usf":  (28.4730, -81.4725, 28.4820, -81.4645),
}
HW = "footway|path|pedestrian|steps|living_street|service|corridor|cycleway|track|unclassified|residential"
ENDPOINTS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
             "https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
LOG = []

def fetch(bbox):
    s, w, n, e = bbox
    q = f'[out:json][timeout:90];way["highway"~"^({HW})$"]["access"!~"^(private|no)$"]({s},{w},{n},{e});out geom;'
    body = urllib.parse.urlencode({"data": q}).encode()
    last = None
    for url in ENDPOINTS:
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, data=body, headers={"User-Agent": "universal-nav-2027 (personal trip planner)"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    return json.load(r)
            except Exception as ex:  # 网络抖动时换节点重试
                detail = ""
                if hasattr(ex, "read"):
                    try:
                        detail = ex.read()[:300].decode("utf-8", "replace")
                    except Exception:
                        pass
                LOG.append(f"{url} 第{attempt+1}次: {ex!r} {detail}")
                last = ex
                time.sleep(5 * (attempt + 1))
    return None

def dist(a, b):
    R = 6371000.0
    t = math.pi / 180
    dl = (b[0] - a[0]) * t
    dg = (b[1] - a[1]) * t
    x = math.sin(dl / 2) ** 2 + math.cos(a[0] * t) * math.cos(b[0] * t) * math.sin(dg / 2) ** 2
    return 2 * R * math.asin(math.sqrt(x))

def build(osm):
    idx, nodes, edges = {}, [], {}
    def nid(p):
        key = (round(p["lat"], 6), round(p["lon"], 6))
        if key not in idx:
            idx[key] = len(nodes)
            nodes.append(list(key))
        return idx[key]
    for el in osm.get("elements", []):
        g = el.get("geometry") or []
        for a, b in zip(g, g[1:]):
            i, j = nid(a), nid(b)
            if i == j:
                continue
            k = (min(i, j), max(i, j))
            edges[k] = round(dist(nodes[i], nodes[j]), 1)
    # 连通分量：OSM 里有些步道没连上（例如入口闸口、未画完的路口），
    # 把 60 米内能接上的小分量用「补接边」连到主路网，补接边在 edges 里第 4 个值标 1
    adj = collections.defaultdict(list)
    for (i, j) in edges:
        adj[i].append(j); adj[j].append(i)
    comp_of, comps = {}, []
    for s0 in range(len(nodes)):
        if s0 in comp_of or s0 not in adj:
            continue
        cid = len(comps); comp, stack = [], [s0]; comp_of[s0] = cid
        while stack:
            u = stack.pop(); comp.append(u)
            for v in adj[u]:
                if v not in comp_of:
                    comp_of[v] = cid; stack.append(v)
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    main_set = set(comps[0]) if comps else set()
    stitched = 0
    changed = True
    rest = [c for c in comps[1:] if len(c) >= 4]
    while changed:
        changed = False
        for c in list(rest):
            best = None
            for u in c:
                for v in main_set:
                    dd = dist(nodes[u], nodes[v])
                    if dd <= 60 and (best is None or dd < best[0]):
                        best = (dd, u, v)
            if best:
                edges[(min(best[1], best[2]), max(best[1], best[2]))] = (round(best[0], 1), 1)
                main_set.update(c); rest.remove(c); stitched += 1; changed = True
    keep = sorted(main_set)
    remap = {o: n for n, o in enumerate(keep)}
    out_nodes = [nodes[o] for o in keep]
    out_edges = []
    for (i, j), d in edges.items():
        if i in remap and j in remap:
            if isinstance(d, tuple):
                out_edges.append([remap[i], remap[j], d[0], 1])
            else:
                out_edges.append([remap[i], remap[j], d])
    return out_nodes, out_edges, {"ways": sum(1 for e in osm.get("elements", []) if e.get("type") == "way"),
                                  "all_nodes": len(nodes), "kept_nodes": len(out_nodes), "edges": len(out_edges),
                                  "components": len(comps), "stitched": stitched}

def main():
    today = datetime.date.today().isoformat()
    for park, bbox in PARKS.items():
        osm = fetch(bbox)
        if osm is None:
            LOG.append(f"{park}: 所有节点都失败")
            continue
        n, e, stats = build(osm)
        LOG.append(f"{park}: {stats}")
        data = {"src": "© OpenStreetMap contributors, ODbL", "date": today, "bbox": bbox,
                "nodes": n, "edges": e, "stats": stats}
        with open(f"data/paths-{park}.json", "w") as f:
            json.dump(data, f, separators=(",", ":"))
        print(park, stats)
        time.sleep(3)
    with open("data/fetch-log.txt", "w") as f:
        f.write(today + "\n" + "\n".join(LOG) + "\n")

if __name__ == "__main__":
    main()
