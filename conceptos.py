# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

from grafo import grafo


# Descripción: aristas únicas (u,v,w) del grafo no dirigido.
def aristas(g):
    return sorted({(min(u, v), max(u, v), w) for u in g for v, w in g[u]}, key=lambda e: (e[2], e[0], e[1]))


# Descripción: Kruskal con Union-Find. Resultado: (aristas del AEM, costo total).
def kruskal(g):
    padre = {n: n for n in g}
    def raiz(x):
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x
    mst, total = [], 0
    for u, v, w in aristas(g):
        if raiz(u) != raiz(v):
            padre[raiz(u)] = raiz(v)
            mst.append((u, v, w)); total += w
    return mst, total


# Descripción: Prim desde un nodo inicial. Resultado: (aristas del AEM, costo total).
def prim(g, inicio="P"):
    dentro, mst, total = {inicio}, [], 0
    while len(dentro) < len(g):
        mejor = None
        for u in dentro:
            for v, w in g[u]:
                if v not in dentro and (mejor is None or w < mejor[2]):
                    mejor = (u, v, w)
        dentro.add(mejor[1]); mst.append(mejor); total += mejor[2]
    return mst, total


# Descripción: grados de cada vértice y nodos de grado impar. Euler: circuito si 0 impares, camino si 2.
def condiciones_euler(g):
    grados = {n: len(g[n]) for n in g}
    impares = [n for n, d in grados.items() if d % 2]
    return grados, impares


# Descripción: Edmonds-Karp (flujo máximo con BFS) sobre dict de capacidades cap[u][v].
def flujo_maximo(cap, s, t):
    res = {u: dict(vs) for u, vs in cap.items()}
    for u in cap:
        for v in cap[u]:
            res.setdefault(v, {}).setdefault(u, 0)
    flujo = 0
    while True:
        pred, cola = {s: None}, [s]
        for u in cola:
            for v, c in res[u].items():
                if c > 0 and v not in pred:
                    pred[v] = u; cola.append(v)
        if t not in pred:
            return flujo
        cam, v = [], t
        while pred[v] is not None:
            cam.append((pred[v], v)); v = pred[v]
        b = min(res[u][v] for u, v in cam)
        for u, v in cam:
            res[u][v] -= b; res[v][u] += b
        flujo += b


if __name__ == "__main__":
    print("Kruskal:", kruskal(grafo))
    print("Prim   :", prim(grafo))
    gr, imp = condiciones_euler(grafo)
    print("Grados:", gr, "| impares:", imp, "->",
          "existe recorrido euleriano" if len(imp) in (0, 2) else "NO existe recorrido euleriano (Fleury no aplica)")
    red = {"S": {"A": 10, "B": 5}, "A": {"B": 15, "T": 10}, "B": {"T": 10}, "T": {}}
    print("Flujo máximo S->T (ejemplo pequeño):", flujo_maximo(red, "S", "T"))
