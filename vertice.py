class Vertice:

    def __init__(self, id, x=0, y=0):

        self.id = id
        self.x = x  # posicao do vertice no desenho
        self.y = y


    def __str__(self):

        return str(self.id)
