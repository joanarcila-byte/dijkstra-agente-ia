# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

import csv, platform, random, statistics, sys, time
from grafo import grafo
from dijkstra import dijkstra, dijkstra_heap

REPETICIONES = 10


# Descripción: genera un grafo no dirigido, conexo, con pesos positivos (1..1000).
# Parámetros: n (vértices), grado_extra (aristas extra ~ grado_extra*n), seed.
# Resultado: dict de adyacencia con nodos "0".."n-1".
def generar_grafo(n, grado_extra=3, seed=0):
    rnd = random.Random(seed)
    g = {str(i): [] for i in range(n)}
    existentes = set()
    def agregar(a, b):
        if a != b and (min(a, b), max(a, b)) not in existentes:
            w = rnd.randint(1, 1000)
            existentes.add((min(a, b), max(a, b)))
            g[str(a)].append((str(b), w)); g[str(b)].append((str(a), w))
    for i in range(1, n):                      # árbol -> garantiza conexidad
        agregar(i, rnd.randrange(i))
    maximo = n * (n - 1) // 2
    objetivo = min(maximo, n - 1 + grado_extra * n)
    while len(existentes) < objetivo:
        agregar(rnd.randrange(n), rnd.randrange(n))
    return g


# Descripción: mide el tiempo (ns) de f(g, origen) repetido; incluye 1 calentamiento.
# Resultado: lista de tiempos en ms.
def medir(f, g, origen, reps=REPETICIONES):
    f(g, origen)                                # calentamiento
    t = []
    for _ in range(reps):
        a = time.perf_counter_ns()
        f(g, origen)
        b = time.perf_counter_ns()
        t.append((b - a) / 1e6)
    return t


# Descripción: corre el experimento, guarda CSV y gráficas. Resultado: filas del CSV.
def main():
    pruebas = [(8, "académico", grafo)] + [(n, d, generar_grafo(n, 3, seed=n)) for n, d in
                                            ((50, "pequeño"), (100, "mediano"), (500, "ampliado"))]
    filas = []
    for n, desc, g in pruebas:                  # los grafos se generan ANTES de medir
        origen = "P" if n == 8 else "0"
        aristas = sum(len(v) for v in g.values()) // 2
        densidad = 2 * aristas / (n * (n - 1))
        for nombre, f in (("Dijkstra_lineal", dijkstra), ("Dijkstra_heapq", dijkstra_heap)):
            t = medir(f, g, origen)
            filas.append({"vertices": n, "aristas": aristas, "densidad": round(densidad, 4),
                          "algoritmo": nombre, "repeticiones": len(t),
                          "mediana_ms": round(statistics.median(t), 4),
                          "promedio_ms": round(statistics.mean(t), 4),
                          "desv_ms": round(statistics.pstdev(t), 4),
                          "min_ms": round(min(t), 4), "max_ms": round(max(t), 4)})
            print(filas[-1])
    with open("datos/mediciones.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
        w.writeheader(); w.writerows(filas)
    with open("datos/entorno.txt", "w", encoding="utf-8") as fh:
        fh.write(f"Sistema: {platform.platform()}\nProcesador: {platform.processor()}\n"
                 f"Python: {sys.version}\nEstructura: listas de adyacencia (dict)\n"
                 f"Repeticiones: {REPETICIONES} + 1 calentamiento\nReloj: time.perf_counter_ns\n")
    graficar(filas)
    return filas


# Descripción: genera gráficas de tiempo vs tamaño (lineal y log-log). Resultado: PNG en informe/.
def graficar(filas):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for nombre in ("Dijkstra_lineal", "Dijkstra_heapq"):
        xs = [f["vertices"] for f in filas if f["algoritmo"] == nombre]
        ys = [f["mediana_ms"] for f in filas if f["algoritmo"] == nombre]
        for a in ax:
            a.plot(xs, ys, marker="o", label=nombre)
    ax[0].set_title("Mediana del tiempo vs vértices"); ax[1].set_title("Escala log-log")
    ax[1].set_xscale("log"); ax[1].set_yscale("log")
    for a in ax:
        a.set_xlabel("Vértices"); a.set_ylabel("Tiempo (ms)"); a.legend(); a.grid(True, alpha=.3)
    plt.tight_layout(); plt.savefig("informe/grafica_tiempos.png", dpi=150)


if __name__ == "__main__":
    main()
