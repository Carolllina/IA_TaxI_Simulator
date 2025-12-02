class Edge:
    def __init__(self, adjacente, distancia, velocidade):
        self.adjacente = str(adjacente)
        self.distancia = distancia
        self.velocidade = velocidade

    def getAdjacente(self):
        return self.adjacente

    def getDistancia(self):
        return self.distancia

    def getVelocidade(self):
        return self.velocidade

    def setAdjacente(self, adjacente):
        self.adjacente = str(adjacente)

    def setDistancia(self, distancia):
        self.distancia = distancia

    def setVelocidade(self, velocidade):
        self.velocidade = velocidade

    def to_dict(self):
        return {
            "adjacente": self.adjacente,
            "distancia": self.distancia,
            "velocidade": self.velocidade,
        }

    def __str__(self):
        return f"Edge({self.adjacente}, dist={self.distancia}, vel={self.velocidade})"

    def __repr__(self):
        return f"Edge(adjacente={self.adjacente!r}, distancia={self.distancia}, velocidade={self.velocidade})"
