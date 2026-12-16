# Integrante1: Joan Manuel Arcila – 2569151

# Docente: Luis Germán Toro Pareja


import heapq

INF = float("inf")

def _validar(grafo, origen, destino):
    if origen not in grafo or (destino is not None and destino not in grafo):
        raise ValueError("Origen o destino no existe en el grafo")
    for u in grafo:
        for v, peso in grafo[u]:
            if peso < 0:
                raise ValueError("Dijkstra no admite pesos negativos")


def _reconstruir(pred, dist, destino):
    if destino is None or dist[destino] == INF:
        return None
    ruta, n = [], destino
    while n is not None:
        ruta.append(n)
        n = pred[n]
    ruta.reverse()
    return ruta


# Descripción: Dijkstra con selección lineal del mínimo (O(V^2)). Implementación propia.
# Parámetros: grafo (listas de adyacencia), origen, destino (None = calcula todo).
# Resultado: dict con ruta, costo, distancias, predecesores, extraidos, relajaciones.
# Ejemplo: dijkstra(grafo,"P","V") -> ruta P,B,D,F,V; costo 1310
def dijkstra(grafo, origen, destino=None):
    _validar(grafo, origen, destino)
    dist = {n: INF for n in grafo}
    pred = {n: None for n in grafo}
    dist[origen] = 0
    fijados, orden, relajaciones = set(), [], 0
    while len(fijados) < len(grafo):
        actual = None
        for n in grafo:                       # selección lineal
            if n not in fijados and dist[n] < INF:
                if actual is None or dist[n] < dist[actual]:
                    actual = n
        if actual is None:                    # el resto es inalcanzable
            break
        fijados.add(actual)
        orden.append(actual)
        if actual == destino:
            break
        for vecino, peso in grafo[actual]:
            if vecino in fijados:
                continue
            nuevo = dist[actual] + peso
            if nuevo < dist[vecino]:
                dist[vecino] = nuevo
                pred[vecino] = actual
                relajaciones += 1
    ruta = _reconstruir(pred, dist, destino)
    return {"ruta": ruta, "costo": dist[destino] if ruta else None,
            "distancias": dist, "predecesores": pred,
            "extraidos": orden, "relajaciones": relajaciones}


# Descripción: Dijkstra con cola de prioridad heapq (O((V+E) log V)), para comparar.
# Parámetros y resultado: iguales a dijkstra().
def dijkstra_heap(grafo, origen, destino=None):
    _validar(grafo, origen, destino)
    dist = {n: INF for n in grafo}
    pred = {n: None for n in grafo}
    dist[origen] = 0
    cola = [(0, origen)]
    fijados, orden, relajaciones = set(), [], 0
    while cola:
        d, actual = heapq.heappop(cola)
        if actual in fijados:
            continue
        fijados.add(actual)
        orden.append(actual)
        if actual == destino:
            break
        for vecino, peso in grafo[actual]:
            if vecino in fijados:
                continue
            nuevo = d + peso
            if nuevo < dist[vecino]:
                dist[vecino] = nuevo
                pred[vecino] = actual
                relajaciones += 1
                heapq.heappush(cola, (nuevo, vecino))
    ruta = _reconstruir(pred, dist, destino)
    return {"ruta": ruta, "costo": dist[destino] if ruta else None,
            "distancias": dist, "predecesores": pred,
            "extraidos": orden, "relajaciones": relajaciones}


if __name__ == "__main__":
    from grafo import grafo
    r = dijkstra(grafo, "P", "V")
    print(r["ruta"], r["costo"], r["extraidos"], r["relajaciones"])
