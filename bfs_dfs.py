# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

from collections import deque


# Descripción: BFS (anchura). Recorre por niveles; da el camino con MENOS ARISTAS (ignora pesos).
# Parámetros: grafo, origen, destino. Resultado: (orden de visita, camino o None).
# Ejemplo: bfs(grafo,"P","V") -> camino de 4 aristas, P-B-E-V (3 aristas) en este grafo
def bfs(grafo, origen, destino):
    visitados, orden, pred = {origen}, [], {origen: None}
    cola = deque([origen])
    while cola:
        u = cola.popleft()
        orden.append(u)
        if u == destino:
            break
        for v, _ in grafo[u]:
            if v not in visitados:
                visitados.add(v)
                pred[v] = u
                cola.append(v)
    return orden, _camino(pred, destino)


# Descripción: DFS (profundidad) iterativo. Explora una rama hasta el fondo; NO garantiza mínimo costo.
# Parámetros: grafo, origen, destino. Resultado: (orden de visita, camino o None).
def dfs(grafo, origen, destino):
    visitados, orden, pred = set(), [], {origen: None}
    pila = [origen]
    while pila:
        u = pila.pop()
        if u in visitados:
            continue
        visitados.add(u)
        orden.append(u)
        if u == destino:
            break
        for v, _ in reversed(grafo[u]):
            if v not in visitados:
                if v not in pred:
                    pred[v] = u
                pila.append(v)
    return orden, _camino(pred, destino)


# Descripción: reconstruye un camino a partir de predecesores. Resultado: lista o None.
def _camino(pred, destino):
    if destino not in pred:
        return None
    ruta, n = [], destino
    while n is not None:
        ruta.append(n)
        n = pred[n]
    return ruta[::-1]


# Descripción: suma de pesos de un camino. Resultado: costo total (int).
def costo_camino(grafo, camino):
    return sum(dict(grafo[a])[b] for a, b in zip(camino, camino[1:]))


if __name__ == "__main__":
    from grafo import grafo
    from dijkstra import dijkstra
    for nombre, f in (("BFS", bfs), ("DFS", dfs)):
        orden, cam = f(grafo, "P", "V")
        print(nombre, "orden:", orden, "camino:", cam, "costo:", costo_camino(grafo, cam))
    r = dijkstra(grafo, "P", "V")
    print("Dijkstra camino:", r["ruta"], "costo:", r["costo"])
