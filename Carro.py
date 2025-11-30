from Graph import Graph
import time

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
        self.ultimoPedido = None #Criei este campo para debug, não sei se vale a pena manter
        self.distanciaPercorridaTotal = 0 
        self.nPedidosCompletos = 0 #este e o campo de cima para calcular a média da distância percorrida por pedido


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

    #Verifica se um carro está ocupado
    def ocupado(self):
        return not self.livre()

    #Atualiza o carro, consuante ele se move ao longo do tempo
    def atualizarCarro (self, g : Graph, seg : int):
        if self.percurso != [] and self.distanciaAteProximoNodo != 0:
            #Pegar na aresta correta
            aresta = g.get_edge(self.nodoAtual, self.percurso[0])
            #print("\nem percurso na aresta "+self.nodoAtual+" ---> "+self.percurso[0]+"\n")
            if aresta == None : #Caso da aresta por alguma razão não existir (nunca deve acontecer, visto que o percurso é dado pelo A*, logo deverá ser possível)
                print("Erro na leitura da aresta")
                return

            (_, distancia, velocidade) = aresta
            #Reduzir 'autonomia' (a distância que é possivel percorrer) e a distância até ao próximo nó
            movimento : float = round(seg * velocidade/3600, 4) # km/s Arredondado a 4 casas para não ficarem aqueles valores todos estranhos
            self.distanciaRestante -= movimento 
            excesso : float = movimento - self.distanciaAteProximoNodo
            self.distanciaAteProximoNodo -= movimento
            self.distanciaPercorridaTotal += movimento

            #Caso o carro tenha chegado ao nó seguinte
            if self.distanciaAteProximoNodo <= 0:
                self.distanciaPercorridaTotal -= excesso
                self.nodoAtual = self.percurso.pop(0)#Elimina a cabeça da lista, tornando o próximo nó na cabeça

                #Verificar se este nó era o último (o carro passa a estar livre)
                if self.percurso == [] :
                    self.distanciaAteProximoNodo = 0
                    self.nPedidosCompletos += 1
                    print("Um cliente entregue :D")

                #Caso não esteja, atualiza a distancia até ao próximo nó para ser igual ao custo (distância) da aresta que vamos agora percorrer
                else:
                    aresta = g.get_edge(self.nodoAtual,self.percurso[0])
                    
                    #Caso em que não encontrou caminho entre o nodo atual e o percurso[0] (Erro)
                    if (aresta == None):
                        print("Pedido = "+str(self.ultimoPedido))
                        print("Percurso = "+str(self.percurso))
                        print("Nodos = "+str(self.nodoAtual)+" -> "+str(self.percurso[0]))
                        print("Aresta = "+str(aresta))
                    
                    self.distanciaAteProximoNodo = aresta[1] # a distancia é o 2º elemento da aresta, vem em metros, guardamos em km

                #Tentar eliminar as repetições desnecessárias
                #while (len(self.percurso) > 0 and self.percurso[0] == self.nodoAtual):
                #    print("\nNodo Atual = "+str(self.nodoAtual)+" id do carro = "+str(self.id))
                #    print("Percurso atual a dar pop (visão pré pop) = "+str(self.percurso))
                #    self.percurso.pop(0)

    #Calcula a média da distância percorrida por pedido
    def distanciaMediaPorPedido(self):
        if self.nPedidosCompletos == 0:
            return 0
        return self.distanciaPercorridaTotal/self.nPedidosCompletos