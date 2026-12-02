"""
Módulo de ordenamiento y búsqueda - Checkpoint final (Aventura Algorítmica)
La Leyenda de Zelda: El Ascenso de Vaati

Algoritmos implementados a mano (sin sorted() ni list.sort()), porque se
usan en dos partes del juego:
    - Inventario: ordenar la bolsa de Link por nombre (merge sort) y buscar
      un objeto con búsqueda binaria.
    - Ranking: ordenar las partidas por puntaje, de mayor a menor (merge sort),
      y buscar a un héroe por su nombre (búsqueda binaria).

¿Por qué merge sort?
    - Es O(n log n) SIEMPRE (mejor, promedio y peor caso), a diferencia de
      inserción o burbuja, que son O(n^2) en el peor caso.
    - Es ESTABLE: si dos partidas tienen el mismo puntaje, conservan el orden
      en que se jugaron.
    - Es recursivo (divide y vencerás), igual que la mazmorra del Checkpoint 2.
    Costo: necesita O(n) de memoria extra para mezclar.

¿Por qué búsqueda binaria?
    En una lista ORDENADA, cada comparación descarta la mitad de lo que queda:
    O(log n) comparaciones. La búsqueda lineal (la de usar_objeto, con 'in')
    revisa uno por uno: O(n). Con 1 000 elementos, la binaria hace como
    máximo 10 comparaciones; la lineal, hasta 1 000.
    Requisito: la lista debe estar ordenada con el MISMO criterio (clave).
"""


def _identidad(valor):
    """Clave por defecto: el valor mismo. Complejidad: O(1)."""
    return valor


def merge_sort(lista, clave=None, descendente=False):
    """
    Ordena con MERGE SORT y retorna una lista NUEVA (no modifica la original).

    Parámetros:
        lista       -> elementos a ordenar.
        clave       -> función que da el valor por el que se ordena
                       (por ejemplo, str.lower o lambda p: p["puntaje"]).
        descendente -> True para ordenar de mayor a menor.

    Caso base: una lista de 0 o 1 elementos ya está ordenada.
    Caso recursivo: dividir a la mitad, ordenar cada mitad y mezclarlas.

    Complejidad: O(n log n) en tiempo (log n niveles de división y O(n) de
    mezcla en cada nivel) y O(n) de memoria extra.
    """
    clave = clave or _identidad
    if len(lista) <= 1:
        return list(lista)
    mitad = len(lista) // 2
    izquierda = merge_sort(lista[:mitad], clave, descendente)
    derecha = merge_sort(lista[mitad:], clave, descendente)
    return _mezclar(izquierda, derecha, clave, descendente)


def _mezclar(izquierda, derecha, clave, descendente):
    """
    Mezcla dos listas ya ordenadas en una sola lista ordenada, tomando cada
    vez el menor (o el mayor, si es descendente) de los dos frentes.
    Con empate se toma el de la izquierda: por eso merge sort es ESTABLE.
    Complejidad: O(len(izquierda) + len(derecha)).
    """
    resultado = []
    i = j = 0
    while i < len(izquierda) and j < len(derecha):
        a, b = clave(izquierda[i]), clave(derecha[j])
        toma_izquierda = a >= b if descendente else a <= b
        if toma_izquierda:
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1
    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado


def busqueda_binaria(lista_ordenada, objetivo, clave=None):
    """
    Busca 'objetivo' en una lista ORDENADA ascendentemente por 'clave'.

    En cada paso compara con el elemento del medio:
        - si es igual, lo encontró;
        - si el objetivo es menor, sigue en la mitad izquierda;
        - si es mayor, sigue en la mitad derecha.

    Retorna la tupla (indice, comparaciones). indice es -1 si no está.
    Complejidad: O(log n), porque cada comparación descarta la mitad.
    """
    clave = clave or _identidad
    buscado = clave(objetivo)
    inicio, fin = 0, len(lista_ordenada) - 1
    comparaciones = 0
    while inicio <= fin:
        medio = (inicio + fin) // 2
        valor = clave(lista_ordenada[medio])
        comparaciones += 1
        if valor == buscado:
            return medio, comparaciones
        if buscado < valor:
            fin = medio - 1
        else:
            inicio = medio + 1
    return -1, comparaciones


def busqueda_lineal(lista, objetivo, clave=None):
    """
    Busca 'objetivo' revisando los elementos uno por uno (sirve aunque la
    lista no esté ordenada). Se usa para comparar con la binaria.
    Retorna la tupla (indice, comparaciones). Complejidad: O(n).
    """
    clave = clave or _identidad
    buscado = clave(objetivo)
    for i, elemento in enumerate(lista):
        if clave(elemento) == buscado:
            return i, i + 1
    return -1, len(lista)


# ----------------------------------------------------------------------
# Autoprueba
# ----------------------------------------------------------------------

if __name__ == "__main__":
    bolsa = ["Pluma de Roc", "Espada Minish", "Jarra Mágica", "Botas de Pegaso",
             "Boomerang Mágico", "Brazalete de Fuerza", "Llave del Jefe"]
    ordenada = merge_sort(bolsa, clave=str.lower)
    print("Bolsa ordenada:", ordenada)
    print("Buscar 'jarra mágica' (binaria):", busqueda_binaria(ordenada, "jarra mágica", str.lower))
    print("Buscar 'jarra mágica' (lineal):", busqueda_lineal(bolsa, "jarra mágica", str.lower))
    print("Buscar algo que no existe:", busqueda_binaria(ordenada, "Trifuerza", str.lower))
    print("Lista vacía:", merge_sort([]), busqueda_binaria([], "x"))
    partidas = [{"n": "A", "p": 50}, {"n": "B", "p": 90}, {"n": "C", "p": 50}]
    print("Ranking (estable con empates):", merge_sort(partidas, lambda x: x["p"], descendente=True))
