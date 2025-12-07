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
        self.pedidosPerdidos = 0
        self.pedidosRealizados = 0
    
    #Converte o estado para string de forma extremamente básica, só usando os métodos __str__ daqueles que contém
    def __str__(self):
        out = "Estado:"
        out = out + str(self.grafo)
        out = out + "\n" + str(self.carrosLivres) + "\n"
        out = out + "\n" + str(self.carrosOcupados) + "\n"
        out = out + "\n" +"Tempo até timer resetar: " +str(self.timer) + "\n"
        out = out + str(self.pedidosNormais)
        out = out + str(self.pedidosUrgentes)
        out = out + str(self.pedidosPremium)
        out = out + "Pedidos perdidos:"+str(self.pedidosPerdidos)
        out = out + "Pedidos realizados:"+str(self.pedidosRealizados)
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

    #Elimina os pedidos que tenham um tempo de espera atual superior ao tempo de espera máximo deles
    def eliminaPedidosExpirados(self):
        for pedido in self.pedidosNormais:
            if pedido.esperaAtual >= pedido.esperaMax:
                self.pedidosNormais.pop(self.pedidosNormais.index(pedido))
                self.pedidosPerdidos += 1
        for pedido in self.pedidosPremium:
            if pedido.esperaAtual >= pedido.esperaMax:
                self.pedidosPremium.pop(self.pedidosPremium.index(pedido))
                self.pedidosPerdidos += 1
        for pedido in self.pedidosUrgentes:
            if pedido.esperaAtual >= pedido.esperaMax:
                self.pedidosUrgentes.pop(self.pedidosUrgentes.index(pedido))
                self.pedidosPerdidos += 1

    #Cria pedidos se já tiver passado tempo suficiente desde o último
    #e associa um carro ao pedido mais prioritário
    def atualizaPedidos(self, segundos : int) -> bool:    
        for pedido in self.pedidosNormais+self.pedidosPremium+self.pedidosUrgentes:
            pedido.incrementaEspera(segundos)

        self.eliminaPedidosExpirados()

        #Verifica se cria um pedido novo
        if (self.timer <= 0):
            pedido = Pedido().pedidoRandom(self.getNodeNames())
            self.acrescentaPedido(pedido)
            self.timer = random.randint(45,120) # cria 1 pedido a cada 45segundos~2minutos
        
        pedido = self.pedidoAConcretizar()
        print("pedidos Normais: "+str(len(self.pedidosNormais)))
        print("pedidos Urgentes: "+str(len(self.pedidosUrgentes)))
        print("pedidos Premium: "+str(len(self.pedidosPremium))+"\n")

        if pedido != None and self.carrosLivres != []: #Há um pedido ao qual responder e carros disponíveis
            #print (pedido)
            if self.escolherCarro(pedido):#True => pedido aceite
                self.popPedido(pedido)
                self.pedidosRealizados += 1

    #Atualiza o estado completo, tanto o timer entre pedidos, como as listas de pedidos e os carros
    def atualizaEstado(self):
        periodo = 1#Periodo de tempo entre cada atualização, 1 = 1seg
        self.timer -= periodo
        self.atualizaPedidos(periodo)
        self.atualizaTodosCarros(periodo)
        #print(self.timer)
        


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
            distanciaCarroCliente.append(distancia)                 

        #print(custos)


        #Adição do custo do caminho entre a posição inicial do carro e a do cliente
        fim = inicio


        for carro in self.carrosLivres:

            #lista de carros livres não dá garantias de que id = posição no array
            indice = self.carrosLivres.index(carro)
            
            #filtro de carros em uso / tipo correto quando se quer elétrico / demasiado pequenos
            if carro.satisfazPedido(pedido): 
                
                inicio:str = carro.nodoAtual
                (caminho, distanciaCarroAteCliente, custoCarroCliente) = self.grafo.procura_aStar(inicio, fim)

                #Guardar uma lista dos caminhos de cada carro, para saber o caminho que o melhor irá percorrer no final
                if caminho[0] != melhorCaminho[indice][0] and len(melhorCaminho[indice]) > 1:#Ter em causa o caso do carro começar já no nodo do cliente
                    melhorCaminho[indice] = caminho + melhorCaminho[indice][1:]
                
                #Momento da atualização do custo consuante os lugares utilizados vs disponíveis
                #TO DO
                pesoLugaresUtilizados : float = 1
                pesoDemora : float = 1
                pesoPoucaAutonomia : float = 1
                pesoEletrico : float = 1
                match pedido.prioridade: #normal / urgente / premium
                    case "normal":
                        #incrementa o custo em até 120% 
                        pesoLugaresUtilizados:float = 1.2 - pedido.numPassageiros/carro.lugares *0.2
                        pesoDemora = 1 + custoCarroCliente/pedido.esperaMax * 0.2
                        pesoPoucaAutonomia += carro.poucaAutonomiaRestante()
                        if pedido.carro == 'Combustão' and carro.tipo == 'Elétrico':
                                pesoEletrico += 0.25
                    case "premium": #importa-se apenas a % de gasolina/bateeria do carro ...?
                        pesoPoucaAutonomia += carro.poucaAutonomiaRestante()

                    #caso seja urgente não é afetado por nada, só importa ser o carro que entrega o cliente mais depressa

                custos[indice] += round(pesoLugaresUtilizados * pesoDemora * pesoPoucaAutonomia * pesoEletrico *custoCarroCliente, 4)
            else:
                #print ("carro inválido para o pedido (demasiado pequeno ou de tipo errado) ")
                custos[indice] = sys.maxsize
        #print("\n\n\n")
        #print(custos)
        
        #Seleção do carro a utilizar, selecionando aquele com menor custo
        minimo = min(custos)
        indiceCarro = custos.index(minimo)
        carro = self.carrosLivres[indiceCarro]
        if custos[indiceCarro] == sys.maxsize:
            #print ("Nenhum carro livre conseguiu satisfazer atualmente o pedido")
            return False
        #print ("\nId do carro selecionado:"+str(indiceCarro)+"; Custo:"+str(minimo))
        #print(carros[indiceCarro])
        custos_ordenados = sorted(custos)
        
        
        #verificar aqui se ele ficou com pouca gasolina e se ele nao tem gasolina 
        # O carro nao tem gasolina suficiente para a viagem  então vai ser escolhido outro e mandado esse atestar
        if(not abast.carro_gasolina_suficiente_viagem_posto(self.grafo, carro, distanciaCarroCliente[indiceCarro], distancia, pedido.destino)):
            print("O carro selecionado não tem gasolina suficiente. \n")
            for custo in custos_ordenados[1:]:
                indiceCarroSuplente = custos.index(custo)#encontrar o índice na lista não ordenada
                # Se este carro já tem gasolina suficiente, escolhe-o
                if abast.carro_gasolina_suficiente_viagem_posto(self.grafo, self.carrosLivres[indiceCarroSuplente], distanciaCarroCliente[indiceCarroSuplente], distancia, pedido.destino):
                    carroSuplente = self.carrosLivres[indiceCarroSuplente]
                    #print("Carro Suplente:", carroSuplente)
                    break
            print("O id do segundo melhor carro é: " + str(carroSuplente) + " e este vai realizar o pedido")
            #Mandar a 1º escolha ir reabastecer
            abast.abastecer_se_preciso(self.grafo, carro)
            carro.insereCarroPorID(self.carrosOcupados)
            self.carrosLivres.pop(indiceCarro)

            #mandar a 2º escolha fazer o caminho
            carroSuplente.ultimoPedido = pedido
            carroSuplente.recebePercurso(melhorCaminho[indiceCarroSuplente], self.grafo)
            carroSuplente.insereCarroPorID(self.carrosOcupados)
            self.carrosLivres.pop(indiceCarroSuplente)
            
        #O carro tem gasolina suficiente para a viagem e até ao posto e + um pouco mas no fim vai atestar
        elif(abast.carro_gasolina_insuficiente_continuar_apos_viagem(self.grafo, carro, distanciaCarroCliente[indiceCarro], distancia, pedido.destino)):
            #Atualização da posição atual do carro (assume teletransporte lol, sem conceito de tempo)
            carro.ultimoPedido = pedido
            carro.recebePercurso(melhorCaminho[indiceCarro], self.grafo)
            abast.abastecer_se_preciso(self.grafo,carro)
            carro.insereCarroPorID(self.carrosOcupados)
            self.carrosLivres.pop(indiceCarro)
            #print("O carro selecionado " + str(indiceCarro) + " realizará a viagem e irá reabastecer de seguida.")
        
        #O carro tem gasolina suficiente para realizar a viagem e continuar a trabalhar sem atestar
        else:
            #print("\n O carro escolhido tem gasolina suficiente para realizar a viagem sem precisar de abastecer no fim")
            carro.ultimoPedido = pedido
            carro.recebePercurso(melhorCaminho[indiceCarro], self.grafo)
            carro.insereCarroPorID(self.carrosOcupados)
            self.carrosLivres.pop(indiceCarro)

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
    
    def getNodeNames(self):
        nomes :list [str] = []
        for nodo in self.grafo.m_nodes:
            nomes.append(nodo.getName())
        return nomes
