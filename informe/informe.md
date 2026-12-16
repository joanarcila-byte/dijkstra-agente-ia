# Informe final – Optimización de rutas con algoritmos de grafos e IA local
**Integrantes:** (completar) · **Docente:** Luis Germán Toro Pareja · **Grupo:** (completar) · **Laboratorio 5**

## 1. Metodología
Grafo G=(V,E) no dirigido, ponderado, conexo y con pesos positivos (8 vértices, 13 aristas; datos sintéticos, metros simulados). Se implementó Dijkstra desde cero con listas de adyacencia, en dos versiones: selección lineal del mínimo y `heapq`. Se programaron BFS, DFS, Kruskal, Prim y flujo máximo como demostración. Los resultados se validaron contra la solución manual y contra Bellman-Ford. Los tiempos se midieron con `time.perf_counter_ns()`, 1 ejecución de calentamiento y 10 repeticiones, con el grafo generado antes del cronómetro y sin impresión dentro del tiempo medido. Los grafos de 50, 100 y 500 vértices son aleatorios y conexos (semilla fija = n; árbol generador más aristas extra; pesos enteros de 1 a 1000).

## 2. Solución manual de Dijkstra (P → V)
Cada celda: distancia (predecesor). Se fija en cada iteración el no fijado de menor distancia.

| Iter. | Fijado | P | A | B | C | D | E | F | V |
|---|---|---|---|---|---|---|---|---|---|
| 0 | inicio | 0 | ∞ | ∞ | ∞ | ∞ | ∞ | ∞ | ∞ |
| 1 | P (0) | 0 | 350 (P) | 520 (P) | ∞ | ∞ | ∞ | ∞ | ∞ |
| 2 | A (350) | 0 | 350 | 520 | 750 (A) | 950 (A) | ∞ | ∞ | ∞ |
| 3 | B (520) | 0 | 350 | 520 | 750 | 740 (B) | 1020 (B) | ∞ | ∞ |
| 4 | D (740) | 0 | 350 | 520 | 750 | 740 | 1020 | 920 (D) | ∞ |
| 5 | C (750) | 0 | 350 | 520 | 750 | 740 | 1020 | 920 | ∞ |
| 6 | F (920) | 0 | 350 | 520 | 750 | 740 | 1020 | 920 | 1310 (F) |
| 7 | E (1020) | 0 | 350 | 520 | 750 | 740 | 1020 | 920 | 1310 |
| 8 | V (1310) | 0 | 350 | 520 | 750 | 740 | 1020 | 920 | 1310 |

Ruta por predecesores: V←F←D←B←P, es decir **P → B → D → F → V, costo 520+220+180+390 = 1310 m**. Nodos extraídos: P, A, B, D, C, F, E, V (8). Relajaciones exitosas: 8. Dijkstra es aplicable porque todos los pesos son positivos: una vez fijado un nodo, ninguna ruta posterior puede mejorarlo. El código produce exactamente estos valores.

## 3. Algoritmos y alcance
| Algoritmo | Resultado en el grafo | Propósito / por qué no reemplaza a Dijkstra |
|---|---|---|
| Dijkstra | P-B-D-F-V, 1310 | Camino de costo mínimo con pesos no negativos. |
| BFS | P-B-E-V, 3 aristas, costo 1370 | Minimiza el **número de aristas**, no el costo. |
| DFS | P-A-D-E-V, costo 1600 | Explora en profundidad; no garantiza mínimo ni menos aristas. |
| Kruskal / Prim | AEM de costo 2000 (7 aristas) | Conectan todos los vértices con costo total mínimo; el camino P–V dentro del árbol (P-A-C-D-F-E-V = 1780) no es el mínimo. |
| Fleury | Grados: P2 A3 B3 C3 D5 E4 F4 V2; impares: A,B,C,D (4) | Un recorrido euleriano exige 0 o 2 vértices impares; aquí **no existe**. Además busca recorrer aristas, no minimizar distancia. |
| Flujo máximo | Ejemplo S→T con capacidades: 15 | Capacidad ≠ distancia; maximiza flujo, no minimiza costo. |

## 4. Resultados de rendimiento
(ver `datos/mediciones.csv` y `informe/grafica_tiempos.png`; las cifras dependen del equipo, por eso se reportan las de la ejecución realizada).

| Vértices | Aristas | Densidad | Lineal mediana (ms) | Lineal prom. (ms) | heapq mediana (ms) | heapq prom. (ms) |
|---|---|---|---|---|---|---|
| 8 | 13 | 0.464 | 0.0063 | 0.0067 | 0.0044 | 0.0049 |
| 50 | 199 | 0.162 | 0.1355 | 0.1386 | 0.0563 | 0.0573 |
| 100 | 399 | 0.081 | 0.4628 | 0.4608 | 0.1318 | 0.1349 |
| 500 | 1999 | 0.016 | 9.6788 | 9.6856 | 0.7557 | 0.766 |

Entorno de esta ejecución: ver `datos/entorno.txt` (**reemplazar por los datos de su equipo al repetir el experimento**). Las desviaciones fueron pequeñas (ver columna `desv_ms`), sin variaciones importantes.

**Análisis.** La versión lineal es O(V²): al pasar de 100 a 500 vértices (×5) el tiempo se multiplicó ≈21 (teoría ≈ 5² = 25). La versión con heap es O((V+E) log V) y creció ≈6 veces para el mismo cambio. En grafos dispersos, como estos (densidad < 0.2), `heapq` es claramente mejor; en grafos muy densos la diferencia se reduciría. Con 8 vértices ambas son irrelevantes en la práctica.

## 5. Agente de IA local
Se usa Ollama con `qwen2.5:0.5b` (servicio en `localhost:11434`). Flujo: Python extrae origen/destino de la consulta, ejecuta **su** Dijkstra y entrega al modelo los resultados estructurados; el modelo solo redacta la explicación. El agente también aplica cambios de peso a las aristas ("peso D-F 600") y analiza el código fuente enviándolo junto con la salida de `pruebas.py`.

### Prueba de consistencia
Ejecutar `python agente.py --consistencia` (12 consultas, incluidos cambios de peso). Se genera `datos/consistencia_agente.csv` con: n.º de consulta, origen, destino, ruta y costo de Python, respuesta del agente y validación. **Pegar aquí la tabla y la precisión obtenidas** con la fórmula Precisión = correctas / evaluadas × 100.

Una respuesta es correcta si contiene la ruta y el costo de Python. **Interpretación (completar con lo observado):** al ser un modelo de 0.5B, se esperan errores de redacción (cambiar el formato de la ruta, omitir el costo o mezclar nodos), pero nunca de cálculo, porque el cálculo lo hace Python. Hubo un resultado en donde el agente agrgaba nodos de mas a la ruta que se le pedía.

| | Algoritmo Python | Agente IA + Python |
|---|---|---|
| Exactitud | Determinística | Igual de ruta/costo; el texto puede fallar |
| Tiempo | ms o menos | Segundos (inferencia del modelo) |
| Memoria | Grafo y estructuras | Más el modelo y el contexto |
| Explicación | Datos / mensajes fijos | Lenguaje natural |

## 6. Limitaciones
Datos sintéticos; grafos aleatorios sin estructura de ciudad; mediciones en un solo equipo y con intérprete Python (las constantes serían distintas en C/C++); el modelo pequeño es poco fiable redactando; la extracción de nodos usa reglas simples, no comprensión general.

## 7. Conclusiones
Dijkstra obtiene la ruta de costo mínimo P-B-D-F-V (1310 m) y coincide con la solución manual. BFS y DFS recorren el grafo pero no minimizan el costo; Kruskal y Prim resuelven otro problema (AEM); Fleury no aplica aquí; el flujo máximo trabaja con capacidades. El rendimiento confirma la complejidad teórica. La IA aporta interacción en lenguaje natural, pero la validez matemática la garantiza el algoritmo y las pruebas.
