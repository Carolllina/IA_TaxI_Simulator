import sys
from Graph import Graph
from node import Node
from Pedidos import Pedido
from Carro import Carro
import random
import time

class Estado:

    #Construtor parametrizado de um Estado, ele recebe o grafo e a lista dos carros
    def __init__(self, g : Graph, carros : list[Carro], pedidos : list[Pedido]):
        self.grafo = g
        self.carros = carros
        self.timer = 0
        self.pedidosNormais = [p for p in pedidos if p.prioridade == "normal"]
        self.pedidosUrgentes = [p for p in pedidos if p.prioridade == "urgente"]
        self.pedidosPremium = [p for p in pedidos if p.prioridade == "premium"]

    
    #Converte o estado para string de forma extremamente básica, só usando os métodos __str__ daqueles que contém
    def __str__(self):
        out = "Estado:"
        out = out + str(self.grafo)
        out = out + "\n" + str(self.carros) + "\n"
        out = out + "\n" +"Tempo até timer resetar: " +str(self.timer) + "\n"
        out = out + self.pedidosNormais.__str__()
        out = out + self.pedidosUrgentes.__str__()
        out = out + self.pedidosPremium.__str__()
        return out


    #Atualiza todos os carros que se tem, considerando um dado periodo de tempo
    def atualizaTodosCarros(self, periodo : int):
        for carro in self.carros :
            carro.atualizarCarro(self.grafo, periodo)
    
    #Acrescenta um pedido à lista a que pertence, dependendo da prioridade
    def acrescentaPedido(self, pedido : Pedido):
        match pedido.prioridade:
            case "urgente":
                self.pedidosUrgentes.append(pedido)
            case "premium":
                self.pedidosPremium.append(pedido)
            case _:
                self.pedidosNormais.append(pedido)

    #Devolve o pedido que deve ser respondido neste instante
    #De futuro se calhar alterar isto para devolver uma lista com os pedidos que necessitam de resposta,
    #para conseguir responder a vários (associar-lhes um carro) no mesmo instante
    def pedidoAConcretizar(self):
        if len(self.pedidosUrgentes) + len(self.pedidosPremium) == 0 and len(self.pedidosNormais) > 0:
            return self.pedidosNormais[0]
        elif len(self.pedidosUrgentes) == 0 and len(self.pedidosPremium) > 0:
            return self.pedidosPremium[0]
        elif self.pedidosUrgentes != []:
            return self.pedidosUrgentes[0]
        else :
            return None
    
    #Retira o pedido que foi respondido da sua lista
    def popPedido(self, pedido : Pedido):
        if pedido != None:
            match pedido.prioridade:
                case "urgente":
                    self.pedidosUrgentes.pop(0)
                case "premium":
                    self.pedidosPremium.pop(0)
                case _:
                    self.pedidosNormais.pop(0)


    #Cria pedidos se já tiver passado tempo suficiente desde o último
    #e associa um carro ao pedido mais prioritário
    def atualizaPedidos(self):
        #Há carros imediatamente disponíveis e há carros com gasolina/bateria
        if not self.todosSemDistanciaRestanteSuficiente(60): # > que o coeficiente de cagasso pq se ñ aquilo empanca ... :c
          
            #Verifica se cria um pedido novo
            if (self.timer <= 0):
                pedido = Pedido().pedidoRandom()
                self.acrescentaPedido(pedido)
                self.timer = random.randint(450,1200) # cria 1 pedido a cada 45segundos~2minutos
            
            pedido = self.pedidoAConcretizar()
            #print("pedidos Normais: "+str(self.pedidosNormais))
            #print("pedidos Urgentes: "+str(self.pedidosUrgentes))
            #print("pedidos Premium: "+str(self.pedidosPremium))

            if pedido != None: #Há um pedido ao qual responder
                print (pedido)
                if self.escolherCarro(pedido):#True => pedido aceite
                    self.popPedido(pedido)
                
                elif self.todosCarrosLivres() and (self.pedidosNormais != [] or self.pedidosPremium != [] or self.pedidosUrgentes != []):
                    #Não há carro que consiga satisfazer o pedido (ainda não há como reabastecer um carro que pudesse servi-lo)
                    self.popPedido(pedido)

                elif self.todosCarrosLivres():
                    return False
            return True
        else:
            return False #Não dá para satisfazer mais pedidos, toca a parar!

    #Atualiza o estado completo, tanto o timer entre pedidos, como as listas de pedidos e os carros
    def atualizaEstado(self):
        periodo = 1#Periodo de tempo entre cada atualização, 1 = 1seg
        self.timer -= periodo
        continua = self.atualizaPedidos()
        self.atualizaTodosCarros(periodo)
        #print(self.timer)
        return continua
        


    #Escolhe o melhor carro para satisfazer um dado pedido, 
    #atualizando-lhe informações como o percurso a fazer e distância do próximo nó
    def escolherCarro (self, pedido : Pedido):

        custos:list[(float)] = list()
        melhorCaminho:list[list[(str)]] = list()  
        distancias:list[(float)] = list()

        #Atualização dos custos, considerando apenas o caminho do cliente
        inicio = pedido.origem 
        fim = pedido.destino
        (caminho, distancia, tempo) = self.grafo.procura_aStar(inicio, fim)
        #print((caminho,distancia,tempo))
        for carro in self.carros:
            custos.append(tempo)
            melhorCaminho.append(caminho)
            distancias.append(distancia)

        #print(custos)


        #Adição do custo do caminho entre a posição inicial do carro e a do cliente
        fim = inicio
        for carro in self.carros:
            #filtro de carros em uso / sem gasolina / tipo correto quando se quer elétrico / demasiado pequenos
            if carro.satisfazPedido(pedido, distancia): 
                
                inicio:str = carro.nodoAtual
                (caminho, distanciaCarroAteCliente, custoCarroCliente) = self.grafo.procura_aStar(inicio, fim)
                
                #Verifica se, com o extra do caminho do carro ao cliente, continua a fazer sentido escolher este carro
                if carro.distanciaRestante > distanciaCarroAteCliente + distancias[carro.id] + 50:
                    #Guardar uma lista dos caminhos de cada carro, para saber o caminho que o melhor irá percorrer no final
                    if caminho[0] != melhorCaminho[carro.id][0] and len(melhorCaminho[carro.id]) > 1:#Ter em causa o caso do carro começar já no nodo do cliente
                        melhorCaminho[carro.id] = caminho + melhorCaminho[carro.id][1:]
                    #Momento da atualização do custo consuante os lugares utilizados vs disponíveis
                    #TO DO
                    pesoLugaresUtilizados : float = 1
                    pesoDemora : float = 1
                    pesoPoucaAutonomia : float = 1
                    match pedido.prioridade: #normal / urgente / premium
                        case "normal":
                            #incrementa o custo em até 120% 
                            pesoLugaresUtilizados:float = 1.2 - pedido.numPassageiros/carro.lugares *0.2
                            #pesoDemora:float = ... #TO DO
                            pesoPoucaAutonomia += carro.poucaAutonomiaRestante()

                        case "premium": #importa-se apenas a % de gasolina/bateeria do carro ...?
                            pesoPoucaAutonomia += carro.poucaAutonomiaRestante()

                        #caso seja urgente não é afetado por nada, só importa ser o carro que entrega o cliente mais depressa


                    custos[carro.id] += round(pesoLugaresUtilizados * pesoDemora * pesoPoucaAutonomia * custoCarroCliente, 4)
                else:
                    #print ("Sem gasolina/bateria suficiente")
                    custos[carro.id] = sys.maxsize
            else:
                #print ("ocupado/sem gasolina suficiente")
                custos[carro.id] = sys.maxsize
        #print("\n\n\n")
        #print(custos)
        
        #Seleção do carro a utilizar, selecionando aquele com menor custo
        minimo = min(custos)
        idCarro = custos.index(minimo)
        if custos[idCarro] == sys.maxsize:
            print ("Nenhum carro conseguiu satisfazer atualmente o pedido")
            return False
        carro = self.carros[idCarro]
        #print ("\nId do carro selecionado:"+str(idCarro)+"; Custo:"+str(minimo))
        #print(carros[idCarro])

        carro.percurso = melhorCaminho[idCarro]
        if carro.percurso[0] == carro.nodoAtual : 
            carro.percurso.pop(0)
        else : #Erro!
            print("Nodo Atual != 1º passo do percurso calculado!!")
            print("Carro começou aqui -> "+str(carro.nodoAtual))
    
        aresta = self.grafo.get_edge(carro.nodoAtual, carro.percurso[0])

        if aresta == None :#Debugging
            print("\nnodo1= "+carro.nodoAtual+" e nodo2= "+carro.percurso[0])
            print("percurso: " + str(carro.percurso))
            print("melhor caminho: " + str(melhorCaminho[idCarro]))
            print("Pedido:\n"+str(pedido)+"\n")
            print("Carro:\n"+str(carro)+"\n")
        carro.distanciaAteProximoNodo = aresta[1]
        carro.ultimoPedido = pedido
        #print("Carro selecionado para o pedido:\n"+str(self.carros[idCarro]))
        return True


    #Verifica se os carros estão todos ocupados
    def todosCarrosOcupados(self):
        ocupados : bool = True
        for carro in self.carros:
            if carro.livre():
                ocupados = False
                break
        return ocupados
    
    #Verifica se os carros estão todos livres
    def todosCarrosLivres(self):
        livres : bool = True
        for carro in self.carros:
            if carro.ocupado():
                livres = False
                break
        return livres
    
    #Verifica se os carros estão todos a necessitar de parar e ir à bomba, false => há algum realmente livre
    def todosSemDistanciaRestanteSuficiente(self, margem : int):
        todosNecessitamIrBomba : bool = True
        for carro in self.carros:
            if carro.distanciaRestante > margem:
                todosNecessitamIrBomba = False
                break
        return todosNecessitamIrBomba
    
    #Calcula a média das distâncias percorridas por cada carro, e devolve-as numa lista 
    #ordenada segundo os ids dos carros a que os valores fazem referência
    def todasAsMediasPorId(self):
        medias : list[int] = list()
        for carro in self.carros:
            medias.insert(carro.id, carro.distanciaMediaPorPedido())
        return medias
    
