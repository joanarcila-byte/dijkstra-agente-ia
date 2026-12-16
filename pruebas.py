# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

import random
from grafo import grafo
from dijkstra import dijkstra, dijkstra_heap, INF


# Descripción: ejecuta las pruebas mínimas del enunciado con assert. Resultado: imprime OK.
def correr():
    r = dijkstra(grafo, "P", "V")
    assert r["ruta"] == ["P", "B", "D", "F", "V"] and r["costo"] == 1310
    assert r["extraidos"] == ["P", "A", "B", "D", "C", "F", "E", "V"] and r["relajaciones"] == 8
    print("OK ruta encontrada P->V (1310)")

    g = {k: list(v) for k, v in grafo.items()}
    g["Z"] = []                                   # nodo aislado
    r = dijkstra(g, "P", "Z")
    assert r["ruta"] is None and r["costo"] is None
    print("OK destino inalcanzable -> sin ruta")

    g = {k: list(v) for k, v in grafo.items()}
    g["P"][0] = ("A", -5)
    try:
        dijkstra(g, "P", "V"); assert False
    except ValueError:
        print("OK pesos negativos rechazados")

    for o, d, c in [("A", "E", 900), ("B", "V", 790), ("C", "V", 820), ("V", "P", 1310), ("P", "P", 0)]:
        assert dijkstra(grafo, o, d)["costo"] == c, (o, d)
        assert dijkstra_heap(grafo, o, d)["costo"] == c
    print("OK otros pares origen/destino")

    random.seed(1)
    from experimentos import generar_grafo
    for n in (8, 30, 60):
        g = generar_grafo(n, 3, seed=n)
        a, b = dijkstra(g, "0")["distancias"], dijkstra_heap(g, "0")["distancias"]
        assert a == b
    print("OK versión lineal == versión heapq en grafos aleatorios")


if __name__ == "__main__":
    correr()
