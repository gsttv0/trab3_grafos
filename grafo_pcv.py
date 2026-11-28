from grafo import Grafo


DEPOSITO = 1  # a rota comeca e termina no nodo 1

# vertices do grafo do enunciado: (id, x, y). x e y sao so a posicao no desenho
VERTICES = [
    (1, 65, 238),
    (2, 110, 102),
    (3, 283, 64),
    (4, 473, 40),
    (8, 243, 262),
    (9, 407, 200),
    (10, 575, 238),
    (12, 145, 395),
    (13, 351, 398),
    (14, 508, 411),
]

# arestas do grafo do enunciado: (origem, destino, peso)
ARESTAS = [
    (1, 2, 20), (1, 8, 29), (1, 12, 29), (1, 13, 37),
    (2, 3, 25), (2, 8, 28), (2, 12, 39),
    (3, 4, 25), (3, 8, 30), (3, 13, 54),
    (4, 9, 23), (4, 10, 33), (4, 14, 56),
    (8, 12, 25), (8, 13, 22),
    (9, 10, 26), (9, 13, 34), (9, 14, 32),
    (10, 14, 30),
    (12, 13, 27),
    (13, 14, 24),
]


def criar_grafo_pcv():

    grafo = Grafo()

    for id, x, y in VERTICES:
        grafo.inserir_vertice(id, x, y)

    for i, (orig, dest, peso) in enumerate(ARESTAS, start=1):
        grafo.inserir_arco(f"a{i}", orig, dest, peso)

    return grafo
