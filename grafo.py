from vertice import Vertice
from arco import Arco


# custo de uma ligacao que nao existe no grafo ("tendendo ao infinito").
# e maior que o custo de qualquer rota valida, entao uma rota impossivel
# sempre perde para uma rota possivel e o AG logo exclui ela da populacao.
# ex.: custo 30254 = rota com 3 ligacoes inexistentes
CUSTO_INEXISTENTE = 10000


class Grafo:

    def __init__(self):

        self.vertices = {}
        self.arcos = {}
        self.custos = {}  # (origem, destino) -> peso, consulta em O(1)


    def inserir_vertice(self, id, x=0, y=0):

        if id in self.vertices:
            raise ValueError(f"o vertice '{id}' ja existe.")

        self.vertices[id] = Vertice(id, x, y)


    def inserir_arco(self, id, orig, dest, val):

        if orig not in self.vertices:
            raise ValueError(f"o vertice '{orig}' nao existe.")

        if dest not in self.vertices:
            raise ValueError(f"o vertice '{dest}' nao existe.")

        if id in self.arcos:
            raise ValueError(f"o arco '{id}' ja existe.")

        self.arcos[id] = Arco(id, orig, dest, val)

        # grafo nao direcionado: o custo vale nos dois sentidos
        self.custos[(orig, dest)] = val
        self.custos[(dest, orig)] = val


    def existe_arco(self, orig, dest):

        return (orig, dest) in self.custos


    def custo(self, orig, dest):

        # ligacao inexistente recebe custo muito alto (penalizacao)
        return self.custos.get((orig, dest), CUSTO_INEXISTENTE)


    def custo_rota(self, rota):

        total = 0

        for i in range(len(rota) - 1):  # soma o custo de cada cidade ate a proxima
            total += self.custo(rota[i], rota[i + 1])

        return total
