import random

from individuo import Individuo
from grafo import CUSTO_INEXISTENTE


class AlgoritmoGenetico:

    def __init__(self, grafo, tamanho_populacao=100,
                 intervalo_geracao=0.50,
                 taxa_cruzamento=0.70,
                 taxa_mutacao=0.01,
                 max_geracoes=50,
                 deposito=1,
                 tamanho_torneio=3):

        self.grafo = grafo

        self.tamanho_populacao = tamanho_populacao
        self.intervalo_geracao = intervalo_geracao  # % da populacao substituida por filhos
        self.taxa_cruzamento = taxa_cruzamento
        self.taxa_mutacao = taxa_mutacao
        self.max_geracoes = max_geracoes
        self.tamanho_torneio = tamanho_torneio

        self.deposito = deposito

        self.populacao = []
        self.geracao = 0  # quantidade de geracoes ja executadas

        self.validar_parametros()


    def validar_parametros(self):

        # limite maximo so para a execucao continuar rapida
        if not 100 <= self.tamanho_populacao <= 5000:
            raise ValueError("A populacao deve ter entre 100 e 5000 individuos.")

        # no maximo 99%: o elitismo sempre mantem pelo menos o melhor individuo
        if not 0.01 <= self.intervalo_geracao <= 0.99:
            raise ValueError("O intervalo de geracao deve estar entre 1% e 99%.")

        if not 0.60 <= self.taxa_cruzamento <= 0.80:
            raise ValueError("A taxa de cruzamento deve estar entre 60% e 80%.")

        if not 0.005 <= self.taxa_mutacao <= 0.01:
            raise ValueError("A taxa de mutacao deve estar entre 0.5% e 1%.")

        if self.max_geracoes < 50:
            raise ValueError("O numero minimo de geracoes e 50.")

        if self.deposito not in self.grafo.vertices:
            raise ValueError("O deposito nao existe no grafo.")

        if len(self.grafo.vertices) < 4:
            raise ValueError("O grafo deve possuir pelo menos 4 vertices.")


    # ---------------- POPULACAO ----------------

    def obter_cidades(self):

        # todas as cidades menos o deposito
        return [id for id in self.grafo.vertices if id != self.deposito]


    def gerar_individuo(self, cidades):

        # o deposito fica fixo no inicio e no fim da rota
        rota = [self.deposito] + cidades + [self.deposito]

        return Individuo(rota, self.grafo.custo_rota(rota))


    def chave(self, rota):

        # 1-2-3-...-1 e 1-...-3-2-1 sao a mesma rota (percorrida ao contrario)
        return min(tuple(rota), tuple(reversed(rota)))


    def gerar_populacao(self):

        self.populacao = []
        self.geracao = 0

        rotas_existentes = set()

        while len(self.populacao) < self.tamanho_populacao:

            cidades = self.obter_cidades()
            random.shuffle(cidades)  # ordem aleatoria das cidades

            individuo = self.gerar_individuo(cidades)

            # nao aceita rota repetida: mantem a diversidade da populacao
            if self.chave(individuo.rota) not in rotas_existentes:
                rotas_existentes.add(self.chave(individuo.rota))
                self.populacao.append(individuo)

        self.ordenar_populacao()


    def ordenar_populacao(self):

        # menor custo primeiro: populacao[0] e sempre o melhor
        self.populacao.sort(key=lambda individuo: individuo.custo)


    def obter_melhor_individuo(self):

        return self.populacao[0]


    # ---------------- SELECAO: TORNEIO ----------------

    def torneio(self):

        # sorteia alguns individuos e o de menor custo vence
        competidores = random.sample(self.populacao, self.tamanho_torneio)

        return min(competidores, key=lambda individuo: individuo.custo)


    # ---------------- CRUZAMENTO: PMX EM 2 PONTOS ----------------

    def cruzamento_pmx(self, pai1, pai2):

        # o cruzamento e feito so nas cidades do meio (sem o deposito)
        cidades1 = pai1.rota[1:-1]
        cidades2 = pai2.rota[1:-1]

        # 2 pontos de corte aleatorios
        corte1, corte2 = sorted(random.sample(range(len(cidades1)), 2))

        filho1 = self.gerar_filho_pmx(cidades1, cidades2, corte1, corte2)
        filho2 = self.gerar_filho_pmx(cidades2, cidades1, corte1, corte2)

        return filho1, filho2


    def gerar_filho_pmx(self, pai1, pai2, corte1, corte2):

        filho = [None] * len(pai1)

        # 1) o filho recebe o segmento entre os cortes do pai1
        filho[corte1:corte2 + 1] = pai1[corte1:corte2 + 1]
        segmento = set(filho[corte1:corte2 + 1])

        # mapeamento do segmento: cidade do pai1 -> cidade do pai2 na mesma posicao
        mapeamento = {pai1[i]: pai2[i] for i in range(corte1, corte2 + 1)}

        # 2) o resto vem do pai2; se a cidade ja esta no segmento,
        #    segue o mapeamento ate achar uma que nao repete
        for i in range(len(pai1)):

            if corte1 <= i <= corte2:
                continue

            cidade = pai2[i]

            while cidade in segmento:
                cidade = mapeamento[cidade]

            filho[i] = cidade

        return filho


    # ---------------- MUTACAO ----------------

    def mutacao(self, cidades):

        # cada cidade tem taxa_mutacao de chance de sofrer mutacao por inversao:
        # inverte o trecho da rota entre ela e outra cidade sorteada.
        # ex.: 2-[3-4-9]-10 -> 2-[9-4-3]-10 (so troca 2 ligacoes da rota)
        for i in range(len(cidades)):

            if random.random() < self.taxa_mutacao:

                j = random.randrange(len(cidades))
                inicio, fim = sorted((i, j))

                cidades[inicio:fim + 1] = cidades[inicio:fim + 1][::-1]


    # ---------------- NOVA GERACAO: ELITISMO ----------------

    def nova_geracao(self):

        quantidade_filhos = round(self.tamanho_populacao * self.intervalo_geracao)
        quantidade_elite = self.tamanho_populacao - quantidade_filhos

        # elitismo: os melhores individuos passam direto para a proxima geracao
        # (a populacao esta ordenada, entao sao os primeiros)
        nova_populacao = self.populacao[:quantidade_elite]

        rotas_existentes = {self.chave(individuo.rota) for individuo in nova_populacao}

        # os piores (quantidade_filhos) sao substituidos por filhos
        while len(nova_populacao) < self.tamanho_populacao:

            pai1 = self.torneio()
            pai2 = self.torneio()

            if random.random() < self.taxa_cruzamento:
                cidades1, cidades2 = self.cruzamento_pmx(pai1, pai2)
            else:
                # sem cruzamento: os filhos sao copias dos pais
                cidades1, cidades2 = pai1.rota[1:-1], pai2.rota[1:-1]

            for cidades in (cidades1, cidades2):

                self.mutacao(cidades)
                filho = self.gerar_individuo(cidades)

                # nao aceita filho repetido: sem isso a populacao vira copias
                # do mesmo individuo e o AG trava numa rota ruim
                if len(nova_populacao) < self.tamanho_populacao and \
                        self.chave(filho.rota) not in rotas_existentes:

                    rotas_existentes.add(self.chave(filho.rota))
                    nova_populacao.append(filho)

        self.populacao = nova_populacao

        self.ordenar_populacao()

        self.geracao += 1


    # ---------------- ACOMPANHAMENTO E RESULTADO ----------------

    def validar_rota(self, rota):

        # comeca e termina no deposito
        if rota[0] != self.deposito or rota[-1] != self.deposito:
            return False

        # visita todas as cidades uma unica vez
        if sorted(rota[1:-1]) != sorted(self.obter_cidades()):
            return False

        # todas as ligacoes existem no grafo
        for i in range(len(rota) - 1):
            if not self.grafo.existe_arco(rota[i], rota[i + 1]):
                return False

        return True


    def texto_populacao(self, quantidade=None):

        # quantidade None = mostra todos
        exibidos = self.populacao[:quantidade]

        texto = ""

        for i, individuo in enumerate(exibidos, start=1):

            texto += f"{i:4}. {individuo}"

            if individuo.custo >= CUSTO_INEXISTENTE:
                texto += " *"  # rota impossivel

            texto += "\n"

        return texto
