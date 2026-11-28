class Individuo:

    # cada individuo e uma rota completa: comeca e termina no deposito
    # ex.: [1, 2, 3, 4, 9, 10, 14, 13, 12, 8, 1]

    def __init__(self, rota, custo):

        self.rota = rota
        self.custo = custo


    def texto_rota(self):

        return "-".join(str(cidade) for cidade in self.rota)


    def __str__(self):

        return f"{self.texto_rota()}  custo={self.custo}"
