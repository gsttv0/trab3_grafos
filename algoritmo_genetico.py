import random
from individuo import Individuo


class AlgoritmoGenetico:

    def __init__(self, grafo, tamanho_populacao=100,
                 intervalo_geracao=0.80,
                 taxa_cruzamento=0.70,
                 taxa_mutacao=0.01,
                 max_geracoes=50,
                 deposito=1):

        self.grafo = grafo

        self.tamanho_populacao = tamanho_populacao
        self.intervalo_geracao = intervalo_geracao
        self.taxa_cruzamento = taxa_cruzamento
        self.taxa_mutacao = taxa_mutacao
        self.max_geracoes = max_geracoes

        self.deposito = deposito

        self.populacao = []
        self.geracao = 0

        self.validar_parametros()


    def validar_parametros(self):

        if self.tamanho_populacao < 100:
            raise ValueError("a populacao deve possuir no minimo 100 individuos.")

        if not 0 < self.intervalo_geracao <= 1:
            raise ValueError("intervalo de geracao invalido.")

        if not 0.60 <= self.taxa_cruzamento <= 0.80:
            raise ValueError("a taxa de cruzamento deve estar entre 60% e 80%.")

        if not 0.005 <= self.taxa_mutacao <= 0.01:
            raise ValueError("a taxa de mutacao deve estar entre 0.5% e 1%.")

        if self.max_geracoes < 50:
            raise ValueError("o numero minimo de geracoes deve ser 50.")

        if self.deposito not in self.grafo.vertices:
            raise ValueError("o deposito nao existe no grafo.")

        if len(self.grafo.vertices) < 3:
            raise ValueError("o grafo deve possuir pelo menos 3 vertices.")


    def obter_cidades(self):

        cidades = []

        for id_vertice in self.grafo.vertices:

            if id_vertice != self.deposito:

                cidades.append(id_vertice)

        return cidades


    def gerar_individuo(self):

        cidades = self.obter_cidades()

        random.shuffle(cidades)

        rota = [self.deposito] + cidades + [self.deposito]

        individuo = Individuo(rota)

        self.avaliar_individuo(individuo)

        return individuo


    def avaliar_individuo(self, individuo):

        rota = individuo.obter_rota()

        custo = self.grafo.calcular_custo_rota(rota)

        individuo.definir_custo(custo)


    def gerar_populacao(self):

        self.populacao = []
        self.geracao = 0

        for i in range(self.tamanho_populacao):

            individuo = self.gerar_individuo()

            self.populacao.append(individuo)

        self.ordenar_populacao()


    def ordenar_populacao(self):

        self.populacao.sort(
            key=lambda individuo: individuo.obter_custo()
        )


    def obter_melhor_individuo(self):

        if len(self.populacao) == 0:
            return None

        self.ordenar_populacao()

        return self.populacao[0]


    def texto_populacao(self, quantidade=10):

        self.ordenar_populacao()

        texto = f"GERACAO {self.geracao}\n\n"

        for i, individuo in enumerate(self.populacao[:quantidade]):

            texto += f"Individuo {i + 1}: {individuo}\n"

        return texto