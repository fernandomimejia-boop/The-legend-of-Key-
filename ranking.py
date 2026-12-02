"""
Módulo de ranking - Checkpoint final (Aventura Algorítmica)
La Leyenda de Zelda: El Ascenso de Vaati

Guarda el puntaje de cada partida en 'ranking.json' (junto a main.py) y
muestra la tabla de héroes ORDENADA con merge sort (ordenamiento.py).
También permite BUSCAR a un héroe por su nombre con búsqueda binaria.

Cada partida se guarda como un diccionario:
    {"nombre": "Link", "puntaje": 455, "rupias": 225, "misiones": 8,
     "salas": 7, "victoria": True}

Puntaje = rupias + 25 por misión completada + 5 por sala descubierta
          + 200 si Link derrotó a Vaati.

Casos límite: si el archivo no existe, está vacío o está dañado, el ranking
empieza vacío con un aviso; nunca se cierra el juego.
"""

import json
import os

import ordenamiento

RUTA_RANKING = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ranking.json")
BONO_VICTORIA = 200


def calcular_puntaje(rupias, misiones, salas, victoria):
    """
    Calcula el puntaje de una partida. Complejidad: O(1).
    """
    return rupias + 25 * misiones + 5 * salas + (BONO_VICTORIA if victoria else 0)


def cargar_ranking(ruta=RUTA_RANKING):
    """
    Lee las partidas guardadas. Si el archivo no existe retorna []; si está
    dañado avisa y retorna [] (no lanza excepciones).
    Complejidad: O(n), n = partidas guardadas.
    """
    if not os.path.exists(ruta):
        return []
    try:
        with open(ruta, encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except (OSError, ValueError):
        print("[!] El libro de héroes está dañado; se empieza un ranking nuevo.")
        return []
    if not isinstance(datos, list):
        return []
    return [p for p in datos if isinstance(p, dict) and isinstance(p.get("puntaje"), int)
            and isinstance(p.get("nombre"), str)]


def guardar_ranking(partidas, ruta=RUTA_RANKING):
    """
    Guarda la lista de partidas en el archivo. Si no se puede escribir,
    avisa y sigue. Retorna True si se guardó. Complejidad: O(n).
    """
    try:
        with open(ruta, "w", encoding="utf-8") as archivo:
            json.dump(partidas, archivo, ensure_ascii=False, indent=2)
        return True
    except OSError:
        print("[!] No se pudo guardar el ranking (sin permiso de escritura).")
        return False


def ordenar_por_puntaje(partidas):
    """
    Ordena de MAYOR a MENOR puntaje con merge sort (estable: con empate
    queda primero quien jugó antes). Complejidad: O(n log n).
    """
    return ordenamiento.merge_sort(partidas, clave=lambda p: p["puntaje"], descendente=True)


def registrar_partida(nombre, rupias, misiones, salas, victoria, ruta=RUTA_RANKING):
    """
    Agrega una partida al ranking, lo guarda y retorna (puntaje, posicion).
    La posición se cuenta en el ranking ordenado (1 = primer lugar).
    Complejidad: O(n log n), por el ordenamiento.
    """
    puntaje = calcular_puntaje(rupias, misiones, salas, victoria)
    partida = {"nombre": nombre, "puntaje": puntaje, "rupias": rupias,
               "misiones": misiones, "salas": salas, "victoria": victoria}
    partidas = cargar_ranking(ruta)
    partidas.append(partida)
    guardar_ranking(partidas, ruta)
    ordenadas = ordenar_por_puntaje(partidas)
    posicion = next(i for i, p in enumerate(ordenadas, start=1) if p is partida)
    return puntaje, posicion


def buscar_heroe(nombre, ruta=RUTA_RANKING):
    """
    Busca la MEJOR partida de un héroe por nombre (sin distinguir mayúsculas):
        1. ordena las partidas por nombre con merge sort  -> O(n log n)
        2. búsqueda binaria del nombre                     -> O(log n)
        3. entre las partidas con ese nombre (contiguas tras ordenar), toma
           la de mayor puntaje.
    Retorna (partida, comparaciones) o (None, comparaciones).
    """
    partidas = cargar_ranking(ruta)
    if not isinstance(nombre, str) or not nombre.strip():
        return None, 0
    por_nombre = ordenamiento.merge_sort(partidas, clave=lambda p: p["nombre"].lower())
    clave = lambda p: p["nombre"].lower() if isinstance(p, dict) else p.lower()
    indice, comparaciones = ordenamiento.busqueda_binaria(por_nombre, nombre.strip(), clave)
    if indice == -1:
        return None, comparaciones
    buscado = nombre.strip().lower()
    mejor = por_nombre[indice]
    k = indice
    while k > 0 and por_nombre[k - 1]["nombre"].lower() == buscado:
        k -= 1
    while k < len(por_nombre) and por_nombre[k]["nombre"].lower() == buscado:
        if por_nombre[k]["puntaje"] > mejor["puntaje"]:
            mejor = por_nombre[k]
        k += 1
    return mejor, comparaciones


def mostrar_ranking(limite=10, destacar=None, ruta=RUTA_RANKING):
    """
    Imprime los 'limite' mejores puntajes, ordenados con merge sort.
    Complejidad: O(n log n).
    """
    partidas = ordenar_por_puntaje(cargar_ranking(ruta))
    print("\n=============== LIBRO DE HÉROES DE HYRULE ===============")
    if not partidas:
        print("  Aún no hay héroes registrados. ¡Termina una partida para aparecer aquí!")
    for i, p in enumerate(partidas[:limite], start=1):
        corona = "👑" if p.get("victoria") else "  "
        marca = "  <- esta partida" if destacar is not None and p == destacar else ""
        print(f"  {i:>2}. {corona} {p['nombre']:<20} {p['puntaje']:>5} pts "
              f"({p.get('misiones', 0)} misiones, {p.get('rupias', 0)} rupias){marca}")
    print(f"  Partidas registradas: {len(partidas)}")
    print("=========================================================")


if __name__ == "__main__":
    import tempfile
    prueba = os.path.join(tempfile.mkdtemp(), "ranking.json")
    print(registrar_partida("Link", 225, 8, 7, True, prueba))
    print(registrar_partida("Zelda", 120, 4, 6, False, prueba))
    print(registrar_partida("Ezlo", 300, 8, 9, True, prueba))
    mostrar_ranking(ruta=prueba)
    print("Buscar 'zelda':", buscar_heroe("zelda", prueba))
    print("Buscar 'Ganon':", buscar_heroe("Ganon", prueba))
    with open(prueba, "w") as f:
        f.write("{dañado")
    print("Archivo dañado ->", cargar_ranking(prueba))
