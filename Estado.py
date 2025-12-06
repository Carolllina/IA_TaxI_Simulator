import sys
from Graph import Graph
from node import Node
from Pedidos import Pedido
from Abastecimento import Abastecimento
from Carro import Carro
import random
import time

class Estado:

    #Construtor parametrizado de um Estado, ele recebe o grafo e a lista dos carros
    def __init__(self, g : Graph, carros : list[Carro], pedidos : list[Pedido]):
        self.grafo = g
        self.carrosLivres = [c for c in carros if c.percurso == [] and c.distanciaAteProximoNodo == 0]
        self.carrosOcupados = [c for c in carros if c.percurso != [] or c.distanciaAteProximoNodo != 0]
        self.timer = 0
        self.pedidosNormais = [p for p in pedidos if p.prioridade == "normal"]
        self.pedidosUrgentes = [p for p in pedidos if p.prioridade == "urgente"]
        self.pedidosPremium = [p for p in pedidos if p.prioridade == "premium"]

    
    #Converte o estado para string de forma extremamente básica, só usando os métodos __str__ daqueles que contém
    def __str__(self):
        out = "Estado:"
        out = out + str(self.grafo)
        out = out + "\n" + str(self.carrosLivres) + "\n"
        out = out + "\n" + str(self.carrosOcupados) + "\n"
        out = out + "\n" +"Tempo até timer resetar: " +str(self.timer) + "\n"
        out = out + self.pedidosNormais.__str__()
        out = out + self.pedidosUrgentes.__str__()
        out = out + self.pedidosPremium.__str__()
        return out


    #Atualiza todos os carros que se tem, considerando um dado periodo de tempo
    def atualizaTodosCarros(self, periodo : int):
        for carro in self.carrosOcupados :
            carro.atualizarCarro(self.grafo, self.carrosLivres, self.carrosOcupados ,periodo)
    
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
    def pedidoAConcretizar(self) -> Pedido:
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
    def atualizaPedidos(self) -> bool:
        #Há carros imediatamente disponíveis e há carros com gasolina/bateria
        if not self.todosSemDistanciaRestanteSuficiente(60): # > que o coeficiente de cagasso pq se ñ aquilo empanca ... :c
          
            #Verifica se cria um pedido novo
            if (self.timer <= 0):
                pedido = Pedido().pedidoRandom()
                self.acrescentaPedido(pedido)
                self.timer = random.randint(45,120) # cria 1 pedido a cada 45segundos~2minutos
            
            pedido = self.pedidoAConcretizar()
            #print("pedidos Normais: "+str(self.pedidosNormais))
            #print("pedidos Urgentes: "+str(self.pedidosUrgentes))
            #print("pedidos Premium: "+str(self.pedidosPremium))

            if pedido != None: #Há um pedido ao qual responder
                #print (pedido)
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
    def escolherCarro (self, pedido : Pedido) -> bool:

        postos = ["Posto Galp Avenida", "Posto Repsol Variante"]
        abast = Abastecimento(postos)

        custos:list[(float)] = list()
        melhorCaminho:list[list[(str)]] = list()  
        distancias:list[(float)] = list()
        distanciaCarroCliente: list[(float)] = list()


        #Atualização dos custos, considerando apenas o caminho do cliente
        inicio = pedido.origem 
        fim = pedido.destino
        (caminho, distancia, tempo) = self.grafo.procura_aStar(inicio, fim)
        #print((caminho,distancia,tempo))
        for carro in self.carrosLivres:
            custos.append(tempo)
            melhorCaminho.append(caminho)
            distancias.append(distancia)
            distanciaCarroCliente.append(distancia)                 

        #print(custos)


        #Adição do custo do caminho entre a posição inicial do carro e a do cliente
        fim = inicio


        for carro in self.carrosLivres:

            #lista de carros livres não dá garantias de que id = posição no array
            indice = self.carrosLivres.index(carro)
            
            #filtro de carros em uso / sem gasolina / tipo correto quando se quer elétrico / demasiado pequenos
            if carro.satisfazPedido(pedido, distancia): 
                
                inicio:str = carro.nodoAtual
                (caminho, distanciaCarroAteCliente, custoCarroCliente) = self.grafo.procura_aStar(inicio, fim)
                #Verifica se, com o extra do caminho do carro ao cliente, continua a fazer sentido escolher este carro
                #carro.distanciaRestante > distanciaCarroAteCliente + distancias[indice] + 50
                if ((abast.carro_gasolina_insuficiente_viagem(self.grafo, carro, custoCarroaoCliente, distancia, pedido.destino))):
                    print("O carro selecionado nao tem gasolina suficiente. \n")
                    #Guardar uma lista dos caminhos de cada carro, para saber o caminho que o melhor irá percorrer no final
                    if caminho[0] != melhorCaminho[indice][0] and len(melhorCaminho[indice]) > 1:#Ter em causa o caso do carro começar já no nodo do cliente
                        melhorCaminho[indice] = caminho + melhorCaminho[indice][1:]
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


                    custos[indice] += round(pesoLugaresUtilizados * pesoDemora * pesoPoucaAutonomia * custoCarroCliente, 4)
                else:
                    #print ("Sem gasolina/bateria suficiente")
                    custos[indice] = sys.maxsize
            else:
                #print ("ocupado/sem gasolina suficiente")
                custos[indice] = sys.maxsize
        #print("\n\n\n")
        #print(custos)
        
        #Seleção do carro a utilizar, selecionando aquele com menor custo
        minimo = min(custos)
        indiceCarro = custos.index(minimo)
        if custos[indiceCarro] == sys.maxsize:
            #print ("Nenhum carro livre conseguiu satisfazer atualmente o pedido")
            return False
        carro = self.carrosLivres[indiceCarro]
        #print ("\nId do carro selecionado:"+str(indiceCarro)+"; Custo:"+str(minimo))
        #print(carros[indiceCarro])
        carro = self.carrosLivres[indiceCarro]
        carros_ordenados = sorted(range(len(custos)), key=lambda i: custos[i])
        custoCarroaoCliente = distanciaCarroCliente[indiceCarro]
        #verificar aqui se ele ficou com pouca gasolina e se ele nao tem gasolina 
        # O carro nao tem gasolina suficiente para a viagem  então vai ser escolhido outro e mandado esse atestar
        if(abast.carro_gasolina_insuficiente_viagem(g, carro, custoCarroaoCliente, distanciaOrigemCDestinoC, pedido.destino)):
            print("O carro selecionado não tem gasolina suficiente. \n")
            for cs in carros_ordenados[1:]:
                # Se este carro já tem gasolina suficiente, escolhe-o
                if abast.carro_gasolina_suficiente_viagem_posto(g, self.carrosLivres[cs], custoCarroaoCliente, distanciaOrigemCDestinoC, pedido.destino):
                    carroSuplente = cs
                    print("Carro Suplente:", carroSuplente)
                    break
            print("O id do segundo melhor carro é: " + str(carroSuplente) + " e este vai realizar o pedido")
            abast.abastecer_se_preciso(g, carro)
            self.carrosLivres[carroSuplente]["posicao"] = pedido.destino
        #O carro tem gasolina suficiente para a viagem o posto e + um pouco mas no fim vai atestar
        elif(abast.carro_gasolina_suficiente_viagem_posto(g, carro, custoCarroaoCliente, distanciaOrigemCDestinoC, pedido.destino)):
            #Atualização da posição atual do carro (assume teletransporte lol, sem conceito de tempo)
            carro["posicao"] = pedido.destino
            abast.abastecer_se_preciso(g,carro)
            print("O carro selecionado" + str(indiceCarro) + "realizou a viagem e foi abastecido.")
        else:
            print("\n O carro escolhido tem gasolina suficiente para realizar a viagem sem precisar de abastecer no fim")
            carro["posicao"] = pedido.destino








        carro.percurso = melhorCaminho[indiceCarro]
        if carro.percurso[0] == carro.nodoAtual : 
            carro.percurso.pop(0)
        else : #Erro!
            print("Nodo Atual != 1º passo do percurso calculado!!")
            print("Carro começou aqui -> "+str(carro.nodoAtual))
    
        aresta = self.grafo.get_edge(carro.nodoAtual, carro.percurso[0])

        if aresta == None :#Debugging
            print("\nnodo1= "+carro.nodoAtual+" e nodo2= "+carro.percurso[0])
            print("percurso: " + str(carro.percurso))
            print("melhor caminho: " + str(melhorCaminho[indiceCarro]))
            print("Pedido:\n"+str(pedido)+"\n")
            print("Carro:\n"+str(carro)+"\n")
        carro.distanciaAteProximoNodo = aresta[1]
        carro.ultimoPedido = pedido
        self.carrosOcupados.insert(carro.id, carro)
        self.carrosLivres.pop(indiceCarro)
        #print("Carro selecionado para o pedido:\n"+str(self.carros[idCarro]))
        return True


    #Verifica se os carros estão todos ocupados
    def todosCarrosOcupados(self) -> bool:
        return len (self.carrosLivres) == 0
    
    #Verifica se os carros estão todos livres
    def todosCarrosLivres(self) -> bool:
        return len (self.carrosOcupados) == 0
    
    #Verifica se os carros estão todos a necessitar de parar e ir à bomba
    #false => ainda existe algum carro com distanciaRestante suficiente para atender alguem futuramente
    def todosSemDistanciaRestanteSuficiente(self, margem : int) -> bool:
        todosNecessitamIrBomba : bool = True
        for carro in self.carrosLivres + self.carrosOcupados:
            if carro.distanciaRestante > margem:
                todosNecessitamIrBomba = False
                break
        return todosNecessitamIrBomba
    
    #Calcula a média das distâncias percorridas por cada carro, e devolve-as numa lista 
    #ordenada segundo os ids dos carros a que os valores fazem referência
    def todasAsMediasPorId(self) -> list[float]:
        medias : list[float] = list()
        for carro in self.carrosLivres + self.carrosOcupados:
            medias.insert(carro.id, carro.distanciaMediaPorPedido())
        return medias
    
