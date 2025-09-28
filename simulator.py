# Simulador de planificación de procesos - SIGET
# Santiago Ramírez

import copy

# Procesos iniciales

procesos = [
    {"id": 1, "nombre": "Sensor-Traffic", "llegada": 0, "rafaga": 8, "prioridad": 2, "datos": 500},
    {"id": 2, "nombre": "Alerta-Emergencia", "llegada": 2, "rafaga": 4, "prioridad": 1, "datos": 200},
    {"id": 3, "nombre": "Batch-Analytics", "llegada": 4, "rafaga": 6, "prioridad": 3, "datos": 800}
]

# Función para imprimir estados de todos los procesos
def imprimir_estados(tiempo, procesos, en_ejecucion):
    print(f"\n⏱️ Tiempo {tiempo}")
    for p in procesos:
        if p["rafaga"] <= 0:
            estado = "Terminado"
        elif tiempo < p["llegada"]:
            estado = "Nuevo"
        elif p["id"] == en_ejecucion:
            estado = "En ejecución"
        elif p.get("bloqueado", False):
            estado = "Bloqueado"
        else:
            estado = "Listo"
        print(f"   P{p['id']} ({p['nombre']}): {estado} | Rafaga restante={p['rafaga']}")


# Algoritmo Round Robin

def round_robin(lista, quantum=2):
    print("\n=== Algoritmo Round Robin (q=2) ===")
    cola = copy.deepcopy(lista)
    tiempo = 0
    timeline = []
    bloqueados = {}

    while any(p["rafaga"] > 0 for p in cola):
        ejecutado = False
        for p in cola:
            if p["rafaga"] > 0 and p["llegada"] <= tiempo and not p.get("bloqueado", False):
                ejecutar = min(quantum, p["rafaga"])
                for i in range(ejecutar):
                    imprimir_estados(tiempo, cola, p["id"])
                    p["rafaga"] -= 1
                    timeline.append(f"t{tiempo}: P{p['id']}")
                    tiempo += 1
                    # Simular bloqueo si ejecuta más de 3 ticks seguidos
                    if i == 2 and p["rafaga"] > 0:
                        p["bloqueado"] = True
                        bloqueados[p["id"]] = tiempo + 2  # se desbloquea en 2 ticks
                        break
                if p["rafaga"] == 0:
                    timeline.append(f"t{tiempo}: P{p['id']} Terminado")
                ejecutado = True
        # Desbloquear procesos
        for pid, t_fin in list(bloqueados.items()):
            if tiempo >= t_fin:
                for p in cola:
                    if p["id"] == pid:
                        p["bloqueado"] = False
                del bloqueados[pid]
        if not ejecutado:  # CPU ociosa
            imprimir_estados(tiempo, cola, None)
            timeline.append(f"t{tiempo}: CPU ociosa")
            tiempo += 1

    print("\nTimeline RR:")
    print(" -> ".join(timeline))


# Algoritmo Prioridad (preemptivo)

def prioridad(lista):
    print("\n=== Algoritmo de Prioridad ===")
    cola = copy.deepcopy(lista)
    tiempo = 0
    timeline = []
    bloqueados = {}

    while any(p["rafaga"] > 0 for p in cola):
        disponibles = [p for p in cola if p["llegada"] <= tiempo and p["rafaga"] > 0 and not p.get("bloqueado", False)]
        if disponibles:
            p = sorted(disponibles, key=lambda x: x["prioridad"])[0]
            imprimir_estados(tiempo, cola, p["id"])
            p["rafaga"] -= 1
            timeline.append(f"t{tiempo}: P{p['id']}")
            tiempo += 1
            # Simular bloqueo después de 3 ticks seguidos
            if p.get("ejec_consec", 0) >= 2 and p["rafaga"] > 0:
                p["bloqueado"] = True
                bloqueados[p["id"]] = tiempo + 2
                p["ejec_consec"] = 0
            else:
                p["ejec_consec"] = p.get("ejec_consec", 0) + 1
            if p["rafaga"] == 0:
                timeline.append(f"t{tiempo}: P{p['id']} Terminado")
        else:
            imprimir_estados(tiempo, cola, None)
            timeline.append(f"t{tiempo}: CPU ociosa")
            tiempo += 1
        # Desbloquear procesos
        for pid, t_fin in list(bloqueados.items()):
            if tiempo >= t_fin:
                for p in cola:
                    if p["id"] == pid:
                        p["bloqueado"] = False
                del bloqueados[pid]

    print("\nTimeline Prioridad:")
    print(" -> ".join(timeline))


# Main

if __name__ == "__main__":
    round_robin(procesos, quantum=2)
    prioridad(procesos)
