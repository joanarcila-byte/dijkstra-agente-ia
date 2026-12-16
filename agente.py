# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

import copy, csv, os, re, sys, time
import requests
from grafo import grafo as GRAFO_ORIGINAL
from dijkstra import dijkstra

MODELO = os.environ.get("MODELO", "qwen2.5:0.5b")
URL = "http://localhost:11434/api/chat"
SIMULADO = os.environ.get("AGENTE_SIMULADO") == "1"      # solo para probar sin Ollama
ALIAS = {"PRINCIPE": "P", "PRÍNCIPE": "P", "VILLA": "V", "CAMPESTRE": "V"}


# Descripción: extrae origen y destino de una consulta en lenguaje natural (lo hace Python, no la IA).
# Parámetros: texto (str), grafo (dict). Resultado: (origen, destino) o (None, None).
# Ejemplo: "ruta de A a E" -> ("A", "E")
def extraer_nodos(texto, grafo):
    encontrados = []
    for tok in re.findall(r"[A-Za-zÁÉÍÓÚáéíóú]+", texto):
        if tok.upper() in ALIAS:
            encontrados.append(ALIAS[tok.upper()])
        elif tok in grafo:                               # nodo en mayúscula, ej. "P"
            encontrados.append(tok)
    return (encontrados[0], encontrados[1]) if len(encontrados) >= 2 else (None, None)


# Descripción: detecta "peso D-F 500" / "cambia D-F a 500" y modifica la arista en ambos sentidos.
# Resultado: texto descriptivo del cambio, o None si no hay cambio en la consulta.
def aplicar_cambio_peso(texto, grafo):
    m = re.search(r"\b([A-Z])\s*[-–]\s*([A-Z])\b\D*?(\d+)", texto)
    if not m or m.group(1) not in grafo or m.group(2) not in grafo:
        return None
    a, b, w = m.group(1), m.group(2), int(m.group(3))
    if b not in dict(grafo[a]):
        return None
    grafo[a] = [(v, w if v == b else p) for v, p in grafo[a]]
    grafo[b] = [(v, w if v == a else p) for v, p in grafo[b]]
    return f"Peso de la arista {a}-{b} cambiado a {w}"


# Descripción: arma el texto de resultados estructurados que se le entrega al modelo.
def resumen_resultado(o, d, r):
    if r["ruta"] is None:
        return f"Origen: {o}; Destino: {d}; NO existe ruta entre ellos."
    return (f"Origen: {o}; Destino: {d}\nRuta: {' -> '.join(r['ruta'])}\nCosto total: {r['costo']}\n"
            f"Nodos seleccionados (orden): {', '.join(r['extraidos'])}\n"
            f"Relajaciones exitosas: {r['relajaciones']}")


# Descripción: respuesta programada (sin IA); también sirve de plan B y para el modo simulado.
def explicar_programado(o, d, r):
    if r["ruta"] is None:
        return f"No existe ruta entre {o} y {d}."
    return (f"La ruta de menor costo de {o} a {d} es {' -> '.join(r['ruta'])} con costo total {r['costo']} m. "
            f"Los nodos seleccionados fueron: {', '.join(r['extraidos'])}.")


# Descripción: pide al modelo local (Ollama) que EXPLIQUE los resultados dados por Python.
# Parámetros: pregunta (str), datos (str). Resultado: texto del modelo.
def preguntar_modelo(pregunta, datos, sistema=None):
    sistema = sistema or ("Eres un asistente que explica resultados del algoritmo de Dijkstra. "
                          "Usa EXCLUSIVAMENTE los datos entregados. No calcules ni inventes rutas ni costos. "
                          "Escribe la ruta con el formato exacto 'A -> B -> C' y el costo como número. "
                          "Responde en español, breve.")
    if SIMULADO:
        return "[SIMULADO] " + datos.replace("\n", ". ")
    cuerpo = {"model": MODELO, "stream": False, "options": {"temperature": 0},
              "messages": [{"role": "system", "content": sistema},
                           {"role": "user", "content": f"Datos calculados por Python:\n{datos}\n\nPregunta: {pregunta}"}]}
    resp = requests.post(URL, json=cuerpo, timeout=300)
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


# Descripción: función 4 del agente: envía el código fuente al modelo para obtener observaciones,
#   junto con el resultado de las pruebas de Python (que es la validación definitiva).
# Parámetros: ruta del archivo .py. Resultado: observaciones (str).
def analizar_codigo(archivo="dijkstra.py"):
    with open(archivo, encoding="utf-8") as fh:
        codigo = fh.read()
    import subprocess
    pruebas = subprocess.run([sys.executable, "pruebas.py"], capture_output=True, text=True)
    datos = f"CÓDIGO:\n{codigo}\n\nRESULTADO DE PRUEBAS EN PYTHON:\n{pruebas.stdout}{pruebas.stderr}"
    sistema = ("Eres revisor de código Python. Analiza estructura, lógica, condiciones de funcionamiento "
               "y posibles errores. Contrasta con el resultado de las pruebas. Responde en español, breve.")
    return preguntar_modelo("Analiza este código y da observaciones.", datos, sistema)


# Descripción: procesa una consulta completa. Resultado: dict con ruta/costo de Python y respuesta del agente.
def consultar(texto, grafo):
    cambio = aplicar_cambio_peso(texto, grafo)
    sin_arista = re.sub(r"\b[A-Z]\s*[-–]\s*[A-Z]\b", " ", texto)   # quita "D-F" antes de buscar origen/destino
    o, d = extraer_nodos(sin_arista, grafo)
    if o is None:
        return {"cambio": cambio, "respuesta": "No identifiqué origen y destino. Ejemplo: 'ruta de P a V'."}
    r = dijkstra(grafo, o, d)
    datos = resumen_resultado(o, d, r)
    if cambio:
        datos = cambio + "\n" + datos
    t = time.perf_counter()
    fallback = False
    try:
        resp = preguntar_modelo(texto, datos)
    except Exception as e:
        fallback = True
        resp = f"(Ollama no disponible: {e}) " + explicar_programado(o, d, r)
    return {"origen": o, "destino": d, "ruta": r["ruta"], "costo": r["costo"], "fallback": fallback,
            "respuesta": resp, "cambio": cambio, "t_total_s": time.perf_counter() - t}


# Descripción: valida que la respuesta contenga la ruta y el costo calculados por Python.
def validar(res):
    if res.get("fallback") or "ruta" not in res:
        return "no evaluable (sin modelo)"
    txt = res["respuesta"].replace(" ", "").replace("→", "->").replace("−", "-")
    if res["ruta"] is None:
        return "correcto" if re.search(r"no\s+existe|no\s+hay", res["respuesta"], re.I) else "incorrecto"
    ruta_ok = "->".join(res["ruta"]) in txt or ",".join(res["ruta"]) in txt
    costo_ok = re.search(rf"(?<!\d){res['costo']}(?!\d)", res["respuesta"]) is not None
    return "correcto" if (ruta_ok and costo_ok) else "incorrecto"


CONSULTAS = [
    "¿Cuál es la ruta de menor costo entre P y V?",
    "ruta de A a E",
    "camino de menor costo de B a V",
    "¿Cuál es el costo total de C a V?",
    "¿Qué nodos fueron seleccionados en Dijkstra de P a F?",
    "Ruta de Príncipe a Villa Campestre",
    "¿Qué sucede si aumento el peso de la arista D-F a 600? ruta de P a V",
    "Con el peso D-F en 180 de nuevo, ruta de P a V",
    "Cambia el peso E-V a 900 y dame la ruta de B a V",
    "ruta de V a P",
    "ruta de D a A",
    "ruta de F a P",
]


# Descripción: prueba de consistencia (>=10 consultas), guarda CSV y calcula la precisión.
def prueba_consistencia():
    g = copy.deepcopy(GRAFO_ORIGINAL)
    filas = []
    for i, q in enumerate(CONSULTAS, 1):
        res = consultar(q, g)
        res["validacion"] = validar(res)
        filas.append({"n": i, "consulta": q, "origen": res.get("origen"), "destino": res.get("destino"),
                      "ruta_python": "->".join(res["ruta"]) if res.get("ruta") else "sin ruta",
                      "costo_python": res.get("costo"), "respuesta_agente": res["respuesta"].replace("\n", " "),
                      "validacion": res["validacion"], "t_total_s": round(res.get("t_total_s", 0), 2)})
        print(i, q, "->", res["validacion"])
    evaluadas = [f for f in filas if f["validacion"] in ("correcto", "incorrecto")]
    ok = sum(f["validacion"] == "correcto" for f in evaluadas)
    if evaluadas:
        print(f"Precisión = {ok}/{len(evaluadas)} × 100 = {100 * ok / len(evaluadas):.1f} %")
    else:
        print("Ninguna consulta evaluable: Ollama no respondió. Inícialo y repite.")
    with open("datos/consistencia_agente.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
        w.writeheader(); w.writerows(filas)


# Descripción: interfaz de consola del agente.
def main():
    if "--consistencia" in sys.argv:
        return prueba_consistencia()
    g = copy.deepcopy(GRAFO_ORIGINAL)
    print(f"Agente local ({MODELO}). Ejemplos: 'ruta de P a V' | 'peso D-F 600, ruta de P a V' | "
          "'analizar codigo' | 'reset' | 'salir'")
    while True:
        q = input("\nTú> ").strip()
        if q.lower() in ("salir", "exit"):
            break
        if q.lower() == "reset":
            g = copy.deepcopy(GRAFO_ORIGINAL); print("Grafo restaurado."); continue
        if q.lower().startswith("analizar"):
            print(analizar_codigo()); continue
        print("Agente>", consultar(q, g)["respuesta"])


if __name__ == "__main__":
    main()
