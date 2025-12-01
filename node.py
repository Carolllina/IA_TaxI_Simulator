# Classe nodo para definiçao dos nodos
# cada nodo tem um nome e um id, poderia ter também um apontador para outro elemento a guardar....
class Node:
    def __init__(self, name, longitude,latitude,id=-1):     #  construtor do nodo....."
        self.m_id = id
        self.m_name = str(name)
        self.longitude = longitude
        self.latitude = latitude
        # posteriormente podera ser colocodo um objeto que armazena informação em cada nodo.....

    def __str__(self):
        return "node " + self.m_name

    def __repr__(self):
        return "node " + self.m_name

    def setId(self, id):
        self.m_id = id

    def getId(self):
        return self.m_id

    def getName(self):
        return self.m_name
    
    def getLon(self):
        return self.longitude
    
    def getLat(self):
        return self.latitude

    def __eq__(self, other):
        return self.m_name == other.m_name

    def __hash__(self):
        return hash(self.m_name)