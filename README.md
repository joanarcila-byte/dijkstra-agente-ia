# Optimización de rutas con grafos e IA local – Laboratorio 5 (Matemáticas Discretas II)

## Instalación
1. Python 3.10+ (https://www.python.org/downloads/, marcar "Add Python to PATH").
2. `pip install -r requirements.txt`
3. Ollama (https://ollama.com/download) y el modelo: `ollama pull qwen2.5:0.5b`
4. Verificar: `ollama list` y http://localhost:11434 ("Ollama is running").

## Ejecución (desde la carpeta del proyecto)
| Comando | Qué hace |
|---|---|
| `python dijkstra.py` | Dijkstra P→V (ruta, costo, extraídos, relajaciones) |
| `python pruebas.py` | Pruebas mínimas (ruta, inalcanzable, negativos, otros pares) |
| `python bfs_dfs.py` | Demo BFS y DFS vs Dijkstra |
| `python conceptos.py` | Demo Kruskal, Prim, condiciones de Euler (Fleury), flujo máximo |
| `python experimentos.py` | Mediciones → `datos/mediciones.csv` y `informe/grafica_tiempos.png` |
| `python agente.py` | Agente en consola (Ollama debe estar activo) |
| `python agente.py --consistencia` | 12 consultas + precisión → `datos/consistencia_agente.csv` |

Dentro del agente: `ruta de P a V`, `peso D-F 600, ruta de P a V`, `reset`, `analizar codigo`, `salir`.
Para usar otro modelo: `set MODELO=qwen3:0.6b` (Windows CMD) o `$env:MODELO="qwen3:0.6b"` (PowerShell).

Dijkstra, BFS, DFS, Kruskal, Prim y flujo máximo están implementados desde cero (sin librerías de grafos).
Python calcula todo; la IA solo explica los resultados.
