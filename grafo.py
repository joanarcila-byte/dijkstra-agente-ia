# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

# Descripción: grafo académico original (Figura 1), no dirigido y ponderado (m simulados).
grafo = {
    "P": [("A", 350), ("B", 520)],
    "A": [("P", 350), ("C", 400), ("D", 600)],
    "B": [("P", 520), ("D", 220), ("E", 500)],
    "C": [("A", 400), ("D", 250), ("F", 450)],
    "D": [("A", 600), ("B", 220), ("C", 250), ("E", 300), ("F", 180)],
    "E": [("B", 500), ("D", 300), ("F", 250), ("V", 350)],
    "F": [("C", 450), ("D", 180), ("E", 250), ("V", 390)],
    "V": [("E", 350), ("F", 390)],
}
