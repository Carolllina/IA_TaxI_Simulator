from random import randint 
from Graph import Graph 



class Edge:
    modifiedEdges = []
    def __init__(self, adjacente, distancia, velocidade):
        self.adjacente = str(adjacente)
        self.distancia = distancia
        self.velocidade = velocidade
        self.contingencia = False

    def getAdjacente(self):
        return self.adjacente

    def getDistancia(self):
        return self.distancia

    def getVelocidade(self):
        return self.velocidade
    
    def getContingencia(self):
        return self.contingencia

    def setAdjacente(self, adjacente):
        self.adjacente = str(adjacente)

    def setDistancia(self, distancia):
        self.distancia = distancia

    def setVelocidade(self, velocidade):
        self.velocidade = velocidade

    def setContingencia(self, contingencia):
        self.contingencia = contingencia

    def to_dict(self):
        return {
            "adjacente": self.adjacente,
            "distancia": self.distancia,
            "velocidade": self.velocidade,
        }

    def __str__(self):
        estado = "congestionada" if self.contingencia else "normal"
        return (
            f"Edge({self.adjacente}, "
            f"dist={self.distancia}, "
            f"vel={self.velocidade}, "
            f"estado={estado})"
        )

    def __repr__(self):
        return (
            f"Edge(adjacente={self.adjacente!r}, "
            f"distancia={self.distancia}, "
            f"velocidade={self.velocidade}, "
            f"contingencia={self.contingencia})"
        )
        
    
    def congestionarEdge(self,nome,edgeIndex):
        self.velocidade = self.velocidade / 2
        self.contingencia = True
        Edge.modifiedEdges.append((self, nome, edgeIndex))
        
    def cancelarCongestionamento(self,origem,indexEdge,gOriginal: Graph):
        normalVel = gOriginal.m_graph[origem][indexEdge].velocidade
        self.velocidade = normalVel
        self.contingencia = False
        
        
    

    
        