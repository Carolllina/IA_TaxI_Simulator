import random
from Graph import Graph
from Pedidos import Pedido
import time
import bisect

class Carro:
    #Carro com todos os parâmetros que ele contém
    def __init__(self, id:int, tipo:str, distanciaMaxima:float, distanciaRestante:float, nodoAtual:str, lugares:int, percurso:list[str], distanciaAteProximoNodo:float, emissaoCO:float,custoKm:float):
        self.id = id
        self.tipo = tipo #Combustão/Elétrico
        self.distanciaMaxima = distanciaMaxima #Distância máxima percorrida com um tanque cheio (km)
        self.distanciaRestante = distanciaRestante #Distância percorrível com o tanque atual (km)
        self.nodoAtual = nodoAtual 
        self.lugares = lugares #Número de lugares do carro (exclui o lugar do condutor)
        self.percurso = percurso 
        self.distanciaAteProximoNodo = distanciaAteProximoNodo #Distância até alcançar o nodo seguinte (km)
        self.distanciaPercorridaTotal = 0 
        self.nPedidosCompletos = 0 #este e o campo de cima para calcular a média da distância percorrida por pedido
        self.tempoEmMovimento = 0
        self.reabastecer = 0 #Se está a ir para um posto de gasolina (0->não está; x->está e quando chegar vai esperar x segundos lá)
        self.ultimoPedido : Pedido = None #Para debugging
        self.emissaoCO = emissaoCO #emissao de CO2 de um veiculo
        self.emissaoCOatual = 0.0
        self.custoKm = custoKm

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
            d["distanciaAteProximoNodo"],
            d.get("emissaoCO", 0.0),
            d["custoKm"]
        )
    

    def __str__(self):
        out = "id: "+str(self.id)+"; tipo: "+str(self.tipo)+";\n"
        out = out + "dist Max: "+str(self.distanciaMaxima)+"; dist Restante Possível: "+str(self.distanciaRestante)+";\n"
        out = out + "nodo Atual: "+str(self.nodoAtual)+ "; lugares: "+str(self.lugares)+";\n"
        out = out + "percurso: "+str(self.percurso)+";\n"
        out = out + "dist Ate Prox Nodo: "+str(self.distanciaAteProximoNodo)+";tempo em serviço: "+str(self.tempoEmMovimento)+";\n"
        out = out + "tempo de reabastecimento: "+str(self.reabastecer)+";\n" 
        return out
    
    def __repr__(self):
        out = "id: "+str(self.id)+"; tipo: "+str(self.tipo)+";\n"
        out = out + "dist Max: "+str(self.distanciaMaxima)+"; dist Restante Possível: "+str(self.distanciaRestante)+";\n"
        out = out + "nodo Atual: "+str(self.nodoAtual)+ "; lugares: "+str(self.lugares)+";\n"
        out = out + "percurso: "+str(self.percurso)+";\n"
        out = out + "dist Ate Prox Nodo: "+str(self.distanciaAteProximoNodo)+";tempo em serviço: "+str(self.tempoEmMovimento)+";\n"
        out = out + "tempo de reabastecimento: "+str(self.reabastecer)+";\n" 
        return out

    #Altera o tempo de espera do carro ao reabastecer consuante o tipo de carro
    def alteraReabastecer(self):
        match self.tipo:
            case "Combustão":
                # self.reabastecer = 360 Valor realista
                self.reabastecer = 20 # 20 segundos logicos
            case "Elétrico" :
                # self.reabastecer = 3600 Valor realista
                self.reabastecer = 200 # 100 segundos logicos

    #Devolve se um carro está ocupado ou não
    def livre(self) -> bool:
        return self.percurso == [] and self.distanciaAteProximoNodo == 0

    #Verifica se um carro está ocupado
    def ocupado(self) -> bool:
        return not self.livre()
    

    #Acrescenta o caminho dado ao percurso do carro
    def recebePercurso(self, caminho : list[str], grafo : Graph):
        caminho.pop(0)
        self.percurso += caminho
        #if self.percurso[0] == self.nodoAtual : 
        #    self.percurso.pop(0)
        #else : #Erro!
        #    print("Nodo Atual != 1º passo do percurso calculado!!")
        #    print("carro começou aqui -> "+str(self.nodoAtual)+" mas esperavam que começasse aqui -> "+str(self.percurso[0]))
        #    print("e o pedido era o seguinte -> "+str(self.ultimoPedido))
    
        if self.percurso == []:
            print("o carro n tem percurso : "+str(self))
            return
        aresta = grafo.get_edge(self.nodoAtual, self.percurso[0])

        if aresta == None :#Debugging
            print("\nnodo1= "+self.nodoAtual+" e nodo2= "+self.percurso[0])
            print("percurso: " + str(self.percurso))
            print("carro:\n"+str(self)+"\n")
        self.distanciaAteProximoNodo = aresta.distancia

    #Verifica se o carro consegue satisfazer o pedido dado, devolve um booleano com a resposta
    #Não considera gasolina/bateria
    def satisfazPedido(self, pedido : Pedido) -> bool:
        livre = self.livre()
        lugaresSuficientes = self.lugares >= pedido.numPassageiros
        #esta distância é a base apenas, entre o cliente e o seu destino, sem a distância do carro ao cliente
        tipoCorreto = pedido.carro == "Combustão" or (pedido.carro == self.tipo)
        return livre and lugaresSuficientes and tipoCorreto

    #Verifica se o carro já está com a bateria/depósito a menos de 30% ou 20%
    def poucaAutonomiaRestante(self) -> float:
        if self.distanciaRestante < self.distanciaMaxima*0.2:
            return 0.2
        elif self.distanciaRestante < self.distanciaMaxima*0.3:
            return 0.1
        else :
            return 0

    #Calcula a média da distância percorrida por pedido
    def distanciaMediaPorPedido(self) -> float:
        if self.nPedidosCompletos == 0:
            return 0
        return round(self.distanciaPercorridaTotal/self.nPedidosCompletos,2)

    #Função que adiciona um carro a uma lista de forma ordenada pelo id do carro
    def insereCarroPorID(self, lista : list):
        keys = [x.id for x in lista]
        idx = bisect.bisect(keys, self.id)
        lista.insert(idx, self)

    #Atualiza o carro, consuante ele se move ao longo do tempo, devolve o custo operacional desta atualização
    def atualizarCarro (self, g : Graph, livres : list, ocupados : list, seg : int, algoritmo):
        movimento : float = 0
        #Atualizar um carro que esteja na bomba a encher o tanque/bateria
        if self.reabastecer != 0 and self.percurso == []:
            self.reabastecer -= seg #Diminuir o tempo que se demora a reabastecer
            if self.reabastecer <= 0:
                self.reabastecer = 0.
                self.distanciaRestante = self.distanciaMaxima #Depósito cheio

                self.insereCarroPorID(livres)
                ocupados.remove(self)
        
        #Atualizar um carro que se está a movimentar
        else:
            #Pegar na aresta correta
            aresta = g.get_edge(self.nodoAtual, self.percurso[0])
            #print("\nem percurso na aresta "+self.nodoAtual+" ---> "+self.percurso[0]+"\n")
            if aresta == None : #Caso da aresta por alguma razão não existir (nunca deve acontecer, visto que o percurso é dado pelo A*, logo deverá ser possível)
                print("Erro na leitura da aresta")
                return 0

            movimento = round(seg * aresta.velocidade/3600, 4) # km/s Arredondado a 4 casas para não ficarem aqueles valores todos estranhos
            self.distanciaRestante -= movimento 
            excesso : float = movimento - self.distanciaAteProximoNodo
            self.distanciaAteProximoNodo -= movimento
            self.distanciaPercorridaTotal += movimento
            self.tempoEmMovimento += seg
            self.emissaoCOatual += movimento * self.emissaoCO

            #Caso o carro tenha chegado ao nó seguinte
            if self.distanciaAteProximoNodo <= 0:
                movimento -= excesso
                self.distanciaPercorridaTotal -= excesso
                self.distanciaRestante += excesso
                self.nodoAtual = self.percurso[0]
                self.distanciaAteProximoNodo = 0
                self.emissaoCOatual -= excesso * self.emissaoCO
                
                #Verificar se este nó era o destino do pedido(e ignorar este caso se o ultimoPedido for None)
                if self.ultimoPedido != None and (self.percurso[0] == self.ultimoPedido.destino):
                    self.nPedidosCompletos += 1
                    #print("Um cliente entregue :D")
            
                self.percurso.pop(0)
                #Caso em que só entregou o cliente e não tem de reabastecer de seguida
            

                if self.percurso == [] and self.reabastecer == 0:
                        #Remove o carro da lista de carros ocupados e coloca-o na lista de carros livres
                        self.insereCarroPorID(livres)
                        ocupados.remove(self)
                        #time.sleep(1)     
                elif self.percurso == []:
                    print("nao fazes nada! na proxima run da função vais começar a descontar o reabastecer")                   
                #Caso ainda falte percorrer percurso, atualiza a distancia até ao próximo nó para ser igual ao custo (distância) da aresta que vamos agora percorrer
                else:
                    aresta = g.get_edge(self.nodoAtual,self.percurso[0])
                    if aresta.contingencia:
                        (novoCaminho,_,_) = algoritmo(self.nodoAtual,self.percurso[-1])
                        # print(novoCaminho)
                        if(len(novoCaminho) > 1):
                            self.percurso = novoCaminho[1:]

                    #Caso em que não encontrou caminho entre o nodo atual e o percurso[0] (Erro)
                    if (aresta == None):
                        print("Percurso = "+str(self.percurso))
                        print("Nodos = "+str(self.nodoAtual)+" -> "+str(self.percurso[0]))
                        print("Aresta = "+str(aresta))
                        print("eu = "+str(self))
                        print("pedido = "+str(self.ultimoPedido))
                        
                    
                    self.distanciaAteProximoNodo = aresta.distancia # a distancia é o 2º elemento da aresta
        return movimento*self.custoKm



    def aleatorizaPosicaoAutonomia(self, locais : list[str]):
        self.distanciaRestante = random.randint(0, self.distanciaMaxima) #Distância percorrível com o tanque atual (km)
        self.nodoAtual = random.choice(locais) 
        self.percurso = [] 
        self.distanciaAteProximoNodo = 0 #Distância até alcançar o nodo seguinte (km)
        self.ultimoPedido = None #Criei este campo para debug, não sei se vale a pena manter
        self.distanciaPercorridaTotal = 0 
        self.nPedidosCompletos = 0 #este e o campo de cima para calcular a média da distância percorrida por pedido
        self.tempoEmMovimento = 0
        self.reabastecer = 0
        self.emissaoCOatual = 0.0
