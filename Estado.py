import sys
from Graph import Graph
from node import Node
from Pedidos import Pedido
from Abastecimento import Abastecimento
from Carro import Carro
import random
import time
from edge import Edge


class Estado:

    #Construtor parametrizado de um Estado, ele recebe o grafo e a lista dos carros
    def __init__(self, g : Graph, carros : list[Carro], pedidos : list[Pedido], nomes : list[str], postos : list[str]):
        self.grafo = g
        self.carrosLivres = [c for c in carros if c.percurso == [] and c.distanciaAteProximoNodo == 0]
        self.carrosOcupados = [c for c in carros if c.percurso != [] or c.distanciaAteProximoNodo != 0]
        self.timer = 0
        self.pedidosNormais = [p for p in pedidos if p.prioridade == "normal"]
        self.pedidosUrgentes = [p for p in pedidos if p.prioridade == "urgente"]
        self.pedidosPremium = [p for p in pedidos if p.prioridade == "premium"]
        self.pedidosPerdidos = 0
        self.pedidosRealizados = 0
        self.nomesNodos = nomes
        self.abastecimento = Abastecimento(postos)
        self.tempo = int(time.time())
        self.custoOperacional = 0
        self.algoritmos = {
            "A*": {
                "func": self.grafo.procura_aStar,
                "somatorio": 0.0,
                "contador": 0,
                "media": 0.0
            },
            "Dijkstra": {
                "func": self.grafo.procura_Dijkstra,
                "somatorio": 0.0,
                "contador": 0,
                "media": 0.0
            },
            "Greedy": {
                "func": self.grafo.greedy,
                "somatorio": 0.0,
                "contador": 0,
                "media": 0.0
            }
        }
        self.kmPercorridosSemPassageiros = 0
    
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
        out = out + "Custo operacional total:"+str(self.custoOperacional)
        out = out + f"Taxa Ocupação Atual: {self.getTaxaOcupacaoAtual():.2f}%\n"
        return out

    #Atualiza todos os carros que se tem, considerando um dado periodo de tempo
    def atualizaTodosCarros(self, periodo : int, algoritmo):
        for carro in self.carrosOcupados :
            self.custoOperacional += carro.atualizarCarro(self.grafo, self.carrosLivres, self.carrosOcupados ,periodo,algoritmo)
    
    #Acrescenta um pedido à lista a que pertence, dependendo da prioridade
    def acrescentaPedido(self, pedido : Pedido):
        match pedido.prioridade:
            case "urgente":
                self.pedidosUrgentes.append(pedido)
            case "premium":
                self.pedidosPremium.append(pedido)
            case _:
                self.pedidosNormais.append(pedido)

    
    #Retira o pedido que foi respondido da sua lista
    def removePedido(self, pedido : Pedido):
        if pedido != None:
            match pedido.prioridade:
                case "urgente":
                    self.pedidosUrgentes.remove(pedido)
                case "premium":
                    self.pedidosPremium.remove(pedido)
                case _:
                    self.pedidosNormais.remove(pedido)

    #Elimina os pedidos que tenham um tempo de espera atual superior ao tempo de espera máximo deles
    def eliminaPedidosExpirados(self):
        for pedido in self.pedidosNormais:
            if pedido.esperaAtual >= pedido.esperaMax:
                self.pedidosNormais.remove(pedido)
                self.pedidosPerdidos += 1
        for pedido in self.pedidosPremium:
            if pedido.esperaAtual >= pedido.esperaMax:
                self.pedidosPremium.remove(pedido)
                self.pedidosPerdidos += 1
        for pedido in self.pedidosUrgentes:
            if pedido.esperaAtual >= pedido.esperaMax:
                self.pedidosUrgentes.remove(pedido)
                self.pedidosPerdidos += 1

    #Cria pedidos se já tiver passado tempo suficiente desde o último
    #e associa um carro ao pedido mais prioritário
    def atualizaPedidos(self, segundos : int, tempo : int, algoritmo_selecionado) -> bool:
        #incrementa o tempo que o cliente passou à espera 
        for pedido in self.pedidosNormais+self.pedidosPremium+self.pedidosUrgentes:
            pedido.incrementaEspera(segundos)

        #Elimina os pedidos que estão à espera há muito tempo
        self.eliminaPedidosExpirados()

        #Verifica se cria um pedido novo
        if (self.timer <= 0):
            pedido = Pedido().pedidoRandom(self.nomesNodos, tempo)
            self.acrescentaPedido(pedido)
            possivelCongestionamento = random.randint(1,25)
            # Remover congestionamento 16%
            if len(self.grafo.modifiedEdges) != 0:
                if possivelCongestionamento > 20 and possivelCongestionamento < 25:
                    origem, indexEdge = self.grafo.modifiedEdges.pop(random.randint(0, len(self.grafo.modifiedEdges)-1))
                    self.grafo.m_graph[origem][indexEdge].cancelarCongestionamento()
            # Gerar congestionamento 4%
            if possivelCongestionamento == 25:
                (edge,nome,edgeIndex) = self.grafo.getRandomEdge()
                # reduzir velocidade
                edge.congestionarEdge(nome,edgeIndex,self.grafo)
            self.timer = random.randint(30,90) # cria 1 pedido a cada 45segundos~2minutos
        
        
        if len(self.pedidosNormais) > 0:
            print("pedidos Normais: " + str(len(self.pedidosNormais)))
        if len(self.pedidosUrgentes) > 0:
            print("pedidos Urgentes: " + str(len(self.pedidosUrgentes)))
        if len(self.pedidosPremium) > 0:
            print("pedidos Premium: " + str(len(self.pedidosPremium)) + "\n")


        #tenta satisfazer os pedidos por ordem (1º urgentes, depois premium e por fim normais)
        for pedido in self.pedidosUrgentes + self.pedidosPremium + self.pedidosNormais:
            if self.carrosLivres != []:#Ainda há carros disponíveis
                algFunction = algoritmo_selecionado["func"]
                start = time.perf_counter()
                carroEscolhido = self.escolherCarro(
                    pedido,
                    algFunction
                )
                end = time.perf_counter()
                tempoResposta = end - start
                algoritmo_selecionado["somatorio"] += tempoResposta
                algoritmo_selecionado["contador"] += 1
                algoritmo_selecionado["media"] = algoritmo_selecionado["somatorio"] / algoritmo_selecionado["contador"]
                if carroEscolhido:#True => pedido aceite
                    self.removePedido(pedido)
                    self.pedidosRealizados += 1
                    #break
            else: 
                break
            
            

    #Atualiza o estado completo, tanto o timer entre pedidos, como as listas de pedidos e os carros
    def atualizaEstado(self,algoritmo_selecionado_string="A*"):
        algoritmo = self.algoritmos.get(algoritmo_selecionado_string)
        if algoritmo is None:
            algoritmo = self.algoritmos["A*"]
            
        periodo = 1#Periodo de tempo entre cada atualização, 1 = 1seg
        self.tempo += periodo
        self.timer -= periodo
        self.atualizaPedidos(periodo, self.tempo, algoritmo)
        self.atualizaTodosCarros(periodo,algoritmo["func"])
        #print(self.timer)
        


    #Escolhe o melhor carro para satisfazer um dado pedido, 
    #atualizando-lhe informações como o percurso a fazer e distância do próximo nó
    def escolherCarro (self, pedido : Pedido, algoritmoProcura) -> bool:
        custos:list[(float)] = list()
        melhorCaminho:list[list[(str)]] = list()  
        distanciaCarroCliente: list[(float)] = list()
        #Atualização dos custos, considerando apenas o caminho do cliente
        inicio = pedido.origem 
        fim = pedido.destino
        (caminho, distancia, tempo) = algoritmoProcura(inicio, fim)
        distanciasCarroAteCliente = list()
        #print((caminho,distancia,tempo))
        for carro in self.carrosLivres:
            custos.append(tempo)
            melhorCaminho.append(caminho)
            distanciaCarroCliente.append(distancia)     
            distanciasCarroAteCliente.append(distancia)            

        #print(custos)

        #Adição do custo do caminho entre a posição inicial do carro e a do cliente
        fim = inicio

        for carro in self.carrosLivres:

            #lista de carros livres não dá garantias de que id = posição no array
            indice = self.carrosLivres.index(carro)
            
            #filtro de carros em uso / tipo correto quando se quer elétrico / demasiado pequenos
            if carro.satisfazPedido(pedido): 
                
                inicio:str = carro.nodoAtual
                (caminho, distanciaCarroAteCliente, custoCarroCliente) = algoritmoProcura(inicio, fim)
                #Carro não é válido para atender o cliente se não chegar até ele a tempo
                if custoCarroCliente > pedido.esperaMax - pedido.esperaAtual:
                    custos[indice] = sys.maxsize

                else:
                    #Guardar uma lista dos caminhos de cada carro, para saber o caminho que o melhor irá percorrer no final
                    if caminho[0] != melhorCaminho[indice][0] and len(melhorCaminho[indice]) > 1:#Ter em causa o caso do carro começar já no nodo do cliente
                        melhorCaminho[indice] = caminho + melhorCaminho[indice][1:]
                    
                    #Momento da atualização do custo consoante os lugares utilizados vs disponíveis
                    pesoLugaresUtilizados : float = 1
                    pesoDemora : float = 1
                    pesoPoucaAutonomia : float = 1
                    pesoEletrico : float = 1
                    pesoEficiencia : float = 1 + carro.custoKm
                    match pedido.prioridade: #normal / urgente / premium
                        case "normal":
                            #incrementa o custo em até 120% 
                            pesoLugaresUtilizados = 1.2 - pedido.numPassageiros/carro.lugares *0.2
                            pesoDemora = 1 + custoCarroCliente/pedido.esperaMax * 0.2
                            pesoPoucaAutonomia += carro.poucaAutonomiaRestante()
                            if pedido.carro == 'Combustão' and carro.tipo == 'Elétrico':
                                pesoEletrico += 0.5
                        case "premium": #importa-se apenas a % de gasolina/bateria do carro ...?
                            pesoDemora = 1 + custoCarroCliente/pedido.esperaMax * 0.2
                            pesoLugaresUtilizados = 1.2 - pedido.numPassageiros/carro.lugares *0.2

                        #caso seja urgente não é afetado por nada, só importa ser o carro que entrega o cliente mais depressa

                    custos[indice] += round(pesoLugaresUtilizados * pesoDemora * pesoPoucaAutonomia * pesoEletrico * pesoEficiencia * custoCarroCliente, 4)
                    distanciasCarroAteCliente[indice] = distanciaCarroAteCliente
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
        
        ##########################Verificação do abastecimento##########################
        
        #verificar aqui se ele ficou com pouca gasolina e se ele nao tem gasolina 
        # O carro nao tem gasolina suficiente para a viagem  então vai ser escolhido outro e mandado esse atestar
        if(not self.abastecimento.carro_gasolina_suficiente_viagem_posto(self.grafo, carro, distanciaCarroCliente[indiceCarro], distancia, pedido.destino,algoritmoProcura)):
            print("O carro selecionado não tem gasolina suficiente. \n")
            carroSuplente = None
            for custo in custos_ordenados[1:]:
                indiceCarroSuplente = custos.index(custo)#encontrar o índice na lista não ordenada
                # Se este carro já tem gasolina suficiente, escolhe-o
                if self.abastecimento.carro_gasolina_suficiente_viagem_posto(self.grafo, self.carrosLivres[indiceCarroSuplente], distanciaCarroCliente[indiceCarroSuplente], distancia, pedido.destino,algoritmoProcura):
                    carroSuplente = self.carrosLivres[indiceCarroSuplente]
                    #print("Carro Suplente:", carroSuplente)
                    break
            print("O id do segundo melhor carro é: " + str(carroSuplente) + " e este vai realizar o pedido")
            #Mandar a 1º escolha ir reabastecer
            self.kmPercorridosSemPassageiros += self.abastecimento.abastecer_carro(self.grafo, carro,algoritmoProcura)
            carro.insereCarroPorID(self.carrosOcupados)
            self.carrosLivres.remove(carro)

            #mandar a 2º escolha fazer o caminho
            if carroSuplente != None:
                self.kmPercorridosSemPassageiros += distanciasCarroAteCliente[indiceCarroSuplente]
                carroSuplente.ultimoPedido = pedido
                carroSuplente.recebePercurso(melhorCaminho[indiceCarroSuplente], self.grafo)
                carroSuplente.insereCarroPorID(self.carrosOcupados)
                self.carrosLivres.remove(carroSuplente)
            else: #Não há carro suplente possível
                return False
            
        #O carro tem gasolina suficiente para a viagem e até ao posto e + um pouco mas no fim vai atestar
        elif(self.abastecimento.carro_gasolina_insuficiente_continuar_apos_viagem(self.grafo, carro, distanciaCarroCliente[indiceCarro], distancia, pedido.destino,algoritmoProcura)):            
            self.kmPercorridosSemPassageiros += distanciasCarroAteCliente[indiceCarro]
            carro.ultimoPedido = pedido
            carro.recebePercurso(melhorCaminho[indiceCarro], self.grafo)
            self.kmPercorridosSemPassageiros += self.abastecimento.abastecer_carro(self.grafo,carro,algoritmoProcura)
            carro.insereCarroPorID(self.carrosOcupados)
            self.carrosLivres.remove(carro)
            #print("O carro selecionado " + str(indiceCarro) + " realizará a viagem e irá reabastecer de seguida.")
        
        #O carro tem gasolina suficiente para realizar a viagem e continuar a trabalhar sem atestar
        else:
            #print("\n O carro escolhido tem gasolina suficiente para realizar a viagem sem precisar de abastecer no fim")
            self.kmPercorridosSemPassageiros += distanciasCarroAteCliente[indiceCarro]
            carro.ultimoPedido = pedido
            carro.recebePercurso(melhorCaminho[indiceCarro], self.grafo)
            carro.insereCarroPorID(self.carrosOcupados)
            self.carrosLivres.remove(carro)

        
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
    
    #Calcula a taxa de ocupação da frota atual
    def getTaxaOcupacaoAtual(self) -> float:
        totalCarros = len(self.carrosLivres) + len(self.carrosOcupados)
        if totalCarros == 0:
            return 0.0
        return (len(self.carrosOcupados) / totalCarros) * 100

    #Calcula a as as emissoes de todos os carros
    def getEmissoesTotais(self) -> int:
        total = 0.0
        for carro in self.carrosLivres + self.carrosOcupados:
            total += carro.emissaoCOatual
        return int(total)