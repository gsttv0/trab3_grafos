import tkinter as tk
from tkinter import messagebox, ttk

from grafo_pcv import criar_grafo_pcv, DEPOSITO
from algoritmo_genetico import AlgoritmoGenetico


# posicao do peso ao longo da aresta (0.5 = no meio). ajustado em algumas
# arestas so para os numeros nao ficarem um em cima do outro no desenho
POSICAO_PESO = {(2, 12): 0.35, (4, 14): 0.72, (1, 13): 0.6}

RAIO_VERTICE = 16


class Interface:

    def __init__(self):

        self.grafo = criar_grafo_pcv()
        self.ag = None

        self.janela = tk.Tk()
        self.janela.title("T3 Grafos - Algoritmo Genetico no Problema do Caixeiro Viajante")

        self.criar_interface()
        self.desenhar_grafo()


    # ---------------- MONTAGEM DA TELA ----------------

    def criar_interface(self):

        # coluna da esquerda: parametros e pergunta de cada geracao
        esquerda = tk.Frame(self.janela, padx=10, pady=10)
        esquerda.pack(side="left", fill="y")

        tk.Label(esquerda, text="PARAMETROS", font=("Arial", 13, "bold")).pack(pady=(0, 10))

        self.campos = {}

        parametros = [
            ("populacao", "Tamanho da populacao (100 a 5000)", "100"),
            ("intervalo", "Intervalo de geracao (% substituida)", "50"),
            ("cruzamento", "Taxa de cruzamento (60 a 80%)", "70"),
            ("mutacao", "Taxa de mutacao (0.5 a 1%)", "1"),
            ("geracoes", "Numero de geracoes (min. 50)", "50"),
        ]

        for chave, texto, padrao in parametros:

            tk.Label(esquerda, text=texto).pack(anchor="w")

            campo = tk.Entry(esquerda, width=10)
            campo.insert(0, padrao)
            campo.pack(anchor="w", pady=(0, 8))

            self.campos[chave] = campo

        tk.Label(esquerda, text="Individuos mostrados por geracao").pack(anchor="w")

        self.combo_quantidade = ttk.Combobox(
            esquerda, values=["10", "20", "Todos"], state="readonly", width=8
        )
        self.combo_quantidade.current(1)
        self.combo_quantidade.pack(anchor="w", pady=(0, 10))

        tk.Button(
            esquerda, text="Iniciar AG", width=24, command=self.iniciar
        ).pack(pady=5)

        moldura = tk.LabelFrame(esquerda, text="Geracao", padx=8, pady=8)
        moldura.pack(fill="x", pady=15)

        self.label_pergunta = tk.Label(
            moldura, text="Configure os parametros e\nclique em Iniciar AG.",
            justify="left", anchor="nw", wraplength=210, height=4
        )
        self.label_pergunta.pack(anchor="w", pady=(0, 8))

        self.botao_sim = tk.Button(
            moldura, text="Sim, mostrar individuos", width=24,
            command=lambda: self.responder(True)
        )
        self.botao_nao = tk.Button(
            moldura, text="Nao", width=24,
            command=lambda: self.responder(False)
        )
        self.botao_fim = tk.Button(
            moldura, text="Rodar ate o fim sem perguntar", width=24,
            command=self.rodar_ate_o_fim
        )

        for botao in (self.botao_sim, self.botao_nao, self.botao_fim):
            botao.pack(pady=2)

        self.habilitar_botoes(False)

        # centro: grafo com a melhor rota destacada
        centro = tk.Frame(self.janela, pady=10)
        centro.pack(side="left", fill="y")

        self.label_rota = tk.Label(centro, text="Melhor rota: -", font=("Arial", 11, "bold"))
        self.label_rota.pack()

        self.label_custo = tk.Label(centro, text="Custo: -", font=("Arial", 16, "bold"), fg="red")
        self.label_custo.pack()

        self.canvas = tk.Canvas(centro, width=620, height=455, bg="white", bd=1, relief="solid")
        self.canvas.pack(pady=5)

        # direita: populacao de cada geracao e historico do melhor custo
        direita = tk.Frame(self.janela, padx=10, pady=10)
        direita.pack(side="left", fill="both", expand=True)

        tk.Label(direita, text="POPULACAO / HISTORICO", font=("Arial", 13, "bold")).pack()
        tk.Label(direita, text="* = rota impossivel (usa ligacao inexistente)").pack()

        self.texto = tk.Text(direita, width=50, height=32, font=("Courier", 9), wrap="word")
        barra = tk.Scrollbar(direita, command=self.texto.yview)
        self.texto.config(yscrollcommand=barra.set)

        barra.pack(side="right", fill="y")
        self.texto.pack(side="left", fill="both", expand=True)


    def habilitar_botoes(self, habilitar):

        estado = "normal" if habilitar else "disabled"

        for botao in (self.botao_sim, self.botao_nao, self.botao_fim):
            botao.config(state=estado)


    def escrever(self, texto):

        self.texto.insert(tk.END, texto + "\n")
        self.texto.see(tk.END)


    def ler_numero(self, chave, nome):

        try:
            return float(self.campos[chave].get().replace(",", "."))
        except ValueError:
            raise ValueError(f"Informe um numero valido em '{nome}'.")


    # ---------------- EXECUCAO DO AG ----------------

    def iniciar(self):

        try:
            populacao = self.ler_numero("populacao", "Tamanho da populacao")
            geracoes = self.ler_numero("geracoes", "Numero de geracoes")

            if populacao != int(populacao) or geracoes != int(geracoes):
                raise ValueError("Populacao e geracoes devem ser numeros inteiros.")

            # os campos estao em %, o AG trabalha com fracao (70% -> 0.70)
            self.ag = AlgoritmoGenetico(
                self.grafo,
                tamanho_populacao=int(populacao),
                intervalo_geracao=self.ler_numero("intervalo", "Intervalo de geracao") / 100,
                taxa_cruzamento=self.ler_numero("cruzamento", "Taxa de cruzamento") / 100,
                taxa_mutacao=self.ler_numero("mutacao", "Taxa de mutacao") / 100,
                max_geracoes=int(geracoes),
                deposito=DEPOSITO,
            )

        except ValueError as erro:
            messagebox.showerror("Parametros invalidos", str(erro))
            return

        self.ag.gerar_populacao()

        self.texto.delete("1.0", tk.END)
        self.escrever("Populacao inicial gerada aleatoriamente.\n")

        self.atualizar_melhor()
        self.perguntar_geracao()


    def perguntar_geracao(self):

        # criterio de parada: numero maximo de geracoes
        if self.ag.geracao >= self.ag.max_geracoes:
            self.fim_das_geracoes()
            return

        # no inicio de cada geracao pergunta se quer ver os individuos
        self.label_pergunta.config(
            text=f"Inicio da geracao {self.ag.geracao + 1} de {self.ag.max_geracoes}.\n\n"
                 "Deseja ver os individuos da populacao?"
        )
        self.habilitar_botoes(True)


    def responder(self, mostrar):

        self.habilitar_botoes(False)

        if mostrar:
            quantidade = self.combo_quantidade.get()
            quantidade = None if quantidade == "Todos" else int(quantidade)

            self.escrever(f"\n--- POPULACAO NO INICIO DA GERACAO {self.ag.geracao + 1} ---")
            self.escrever(self.ag.texto_populacao(quantidade))

        self.executar_geracao()
        self.perguntar_geracao()


    def rodar_ate_o_fim(self):

        self.habilitar_botoes(False)

        while self.ag.geracao < self.ag.max_geracoes:
            self.executar_geracao()

        self.fim_das_geracoes()


    def executar_geracao(self):

        self.ag.nova_geracao()

        melhor = self.ag.obter_melhor_individuo()
        self.escrever(f"Geracao {self.ag.geracao:3}: melhor custo = {melhor.custo}")

        self.atualizar_melhor()


    def fim_das_geracoes(self):

        self.label_pergunta.config(text=f"{self.ag.max_geracoes} geracoes concluidas.")

        continuar = messagebox.askyesno(
            "Criterio de parada",
            f"O AG chegou a {self.ag.max_geracoes} geracoes.\n\n"
            "Deseja continuar por mais 20 geracoes?"
        )

        if continuar:
            self.ag.max_geracoes += 20
            self.perguntar_geracao()
        else:
            self.mostrar_resultado()


    def mostrar_resultado(self):

        melhor = self.ag.obter_melhor_individuo()

        if self.ag.validar_rota(melhor.rota):
            situacao = "Rota valida: visita todas as cidades uma vez e volta ao deposito."
        else:
            situacao = "Rota INVALIDA: ainda usa ligacao inexistente. Rode mais geracoes."

        self.desenhar_grafo(melhor.rota)
        self.label_rota.config(text="MELHOR ROTA: " + " -> ".join(str(c) for c in melhor.rota))
        self.label_custo.config(text=f"CUSTO TOTAL: {melhor.custo}")
        self.label_pergunta.config(text="Execucao finalizada.")

        self.escrever(f"\n=== RESULTADO FINAL ({self.ag.geracao} geracoes) ===")
        self.escrever(f"Rota: {melhor.texto_rota()}")
        self.escrever(f"Custo: {melhor.custo}")
        self.escrever(situacao)

        messagebox.showinfo(
            "Resultado",
            f"Melhor rota encontrada:\n{melhor.texto_rota()}\n\n"
            f"Custo: {melhor.custo}\n\n{situacao}"
        )


    def atualizar_melhor(self):

        melhor = self.ag.obter_melhor_individuo()

        self.label_rota.config(text=f"Melhor rota da geracao {self.ag.geracao}: {melhor.texto_rota()}")
        self.label_custo.config(text=f"Custo: {melhor.custo}")

        self.desenhar_grafo(melhor.rota)


    # ---------------- DESENHO DO GRAFO ----------------

    def desenhar_grafo(self, rota=None):

        canvas = self.canvas
        canvas.delete("all")

        vertices = self.grafo.vertices

        # pares de cidades vizinhas na rota (sem sentido: 1-2 e 2-1 sao iguais)
        ligacoes_rota = set()

        if rota:
            for i in range(len(rota) - 1):
                ligacoes_rota.add(frozenset((rota[i], rota[i + 1])))

        # ligacoes da rota que nao existem no grafo: tracejado laranja
        for ligacao in ligacoes_rota:

            a, b = tuple(ligacao)

            if not self.grafo.existe_arco(a, b):
                canvas.create_line(
                    vertices[a].x, vertices[a].y, vertices[b].x, vertices[b].y,
                    fill="orange", width=2, dash=(6, 4)
                )

        # arestas do grafo: as que fazem parte da rota ficam em vermelho
        for arco in self.grafo.arcos.values():

            x1, y1 = vertices[arco.orig].x, vertices[arco.orig].y
            x2, y2 = vertices[arco.dest].x, vertices[arco.dest].y

            na_rota = frozenset((arco.orig, arco.dest)) in ligacoes_rota

            cor = "red" if na_rota else "#9aa5b1"
            canvas.create_line(x1, y1, x2, y2, fill=cor, width=4 if na_rota else 1.5)

            t = POSICAO_PESO.get((arco.orig, arco.dest), 0.5)
            xp = x1 + (x2 - x1) * t
            yp = y1 + (y2 - y1) * t

            canvas.create_rectangle(xp - 11, yp - 8, xp + 11, yp + 8, fill="white", outline="")
            canvas.create_text(
                xp, yp, text=str(arco.val),
                fill="red" if na_rota else "black", font=("Arial", 9, "bold")
            )

        # vertices (o deposito fica em rosa, como no enunciado)
        for vertice in vertices.values():

            cor = "#f4b6b6" if vertice.id == DEPOSITO else "white"

            canvas.create_oval(
                vertice.x - RAIO_VERTICE, vertice.y - RAIO_VERTICE,
                vertice.x + RAIO_VERTICE, vertice.y + RAIO_VERTICE,
                fill=cor, outline="#1f4e79", width=2
            )
            canvas.create_text(vertice.x, vertice.y, text=str(vertice.id), font=("Arial", 10, "bold"))

        canvas.create_text(
            10, 445, anchor="w", font=("Arial", 8),
            text="vermelho = melhor rota   |   laranja tracejado = ligacao inexistente   |   rosa = deposito"
        )


    def executar(self):

        self.janela.mainloop()
