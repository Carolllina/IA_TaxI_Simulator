from Graph import Graph

class Carro:
    #Carro com todos os parâmetros que ele contém
    def __init__(self, id:int, tipo:str, distanciaMaxima:float, distanciaRestante:float, nodoAtual:str, lugares:int, percurso:list[str], distanciaAteProximoNodo:float):
        self.id = id
        self.tipo = tipo #Combustão/Elétrico
        self.distanciaMaxima = distanciaMaxima #Distância máxima percorrida com um tanque cheio (km)
        self.distanciaRestante = distanciaRestante #Distância percorrível com o tanque atual (km)
        self.nodoAtual = nodoAtual 
        self.lugares = lugares #Número de lugares do carro (exclui o lugar do condutor)
        self.percurso = percurso 
        self.distanciaAteProximoNodo = distanciaAteProximoNodo #Distância até alcançar o nodo seguinte (km)

    @classmethod
    def from_dict(cls, d: dict):
        return cls(
            d["id"],
            d["tipo"],
            d["distanciaMaxima"],
            d["distanciaRestante"],
            d["nodoAtual"],
            d["lugares"],
            d["percurso"],
            d["distanciaAteProximoNodo"]
        )
    

    def __str__(self):
        out = "id: "+str(self.id)+"; tipo: "+str(self.tipo)+";\n"
        out = out + "dist Max: "+str(self.distanciaMaxima)+"; dist Restante Possível: "+str(self.distanciaRestante)+";\n"
        out = out + "nodo Atual: "+str(self.nodoAtual)+ "; lugares: "+str(self.lugares)+";\n"
        out = out + "percurso: "+str(self.percurso)+";\n"
        out = out + "dist Ate Prox Nodo: "+str(self.distanciaAteProximoNodo)+";\n"
        return out
    
    #Devolve se um carro está ocupado ou não
    def livre(self):
        return self.percurso == [] and self.distanciaAteProximoNodo == 0

    #Atualiza o carro, consuante ele se move ao longo do tempo
    def atualizarCarro (self, g : Graph, seg : int):
        if self.percurso != [] and self.distanciaAteProximoNodo != 0:
            #Pegar na aresta correta
            aresta = g.get_edge(self.nodoAtual, self.percurso[0])
            print("\nem percurso na aresta "+self.nodoAtual+" ---> "+self.percurso[0]+"\n")
            if aresta == None : #Caso da aresta por alguma razão não existir (nunca deve acontecer, visto que o percurso é dado pelo A*, logo deverá ser possível)
                print("Erro na leitura da aresta")
                return

            (_, distancia, velocidade) = aresta
            #Reduzir 'autonomia' (a distância que é possivel percorrer) e a distância até ao próximo nó
            movimento : float = seg * velocidade/3600 # km/s
            self.distanciaRestante -= movimento 
            self.distanciaAteProximoNodo -= movimento

            #Caso o carro tenha chegado ao nó seguinte
            if self.distanciaAteProximoNodo <= 0:
                self.nodoAtual = self.percurso.pop(0)
                
                #Verificar se esta nó era o último (o carro passa a estar livre)
                if self.percurso == [] :
                    self.distanciaAteProximoNodo = 0
                #Caso não esteja, atualiza a distancia até ao próximo nó para ser igual ao custo (distância) da aresta que vamos agora percorrer
                else:
                    aresta = g.get_edge(self.nodoAtual,self.percurso[0])
                    self.distanciaAteProximoNodo = aresta[1]*0.001 # a distancia é o 2º elemento da aresta, vem em metros, guardamos em km



