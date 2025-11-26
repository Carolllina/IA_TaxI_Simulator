from Graph import Graph
from node import Node
from Pedidos import Pedido


class Estado:

    #Construtor parametrizado de um Estado, ele recebe o grafo e a lista dos carros
    def __init__(self, g : Graph, carros : list[dict]):
        self.grafo = g
        self.carros = carros

    
    #Converte o estado para string de forma extremamente básica, só usando os métodos __str__ daqueles que contém
    def __str__(self):
        out = "Estado:"
        out = out + self.grafo.__str__()
        out = out + "\n" + self.carros.__str__() + "\n"
        return out
    
    #Converte a informação de todos os carros para uma string
    def printCarros(self):
        return self.carros.__str__()
        
    
    #Atualiza todos os carros que se tem (TODO consuante o tempo dado)
    def atualizaTodosCarros(self):
        for carro in self.carros :
            carro.atualizarCarro(self.grafo, 1)

    


    #Escolhe o melhor carro para satisfazer um dado pedido, 
    #atualizando-lhe informações como o percurso a fazer e distância do próximo nó
    def escolherCarro (self, pedido : Pedido):
        custos:list[(float)] = list()
        #Atualização dos custos, considerando apenas o caminho do cliente
        inicio = pedido.origem 
        fim = pedido.destino
        resultado = self.grafo.procura_Dijkstra(inicio, fim)
        #print(resultado)
        for index, custo in enumerate(custos):
            custos[index] = resultado[1]


        melhorCaminho = list()  

        #Adição do custo do caminho entre a posição inicial do carro e a do cliente
        fim = inicio
        for carro in self.carros:
            #filtro de carros em uso / sem gasolina / demasiado pequenos -> um if?
            inicio:str = carro.posicao

            procura = self.grafo.procura_Dijkstra(inicio, fim)
            custoCarroAteCliente:float = procura[1]
            #Guardar uma lista dos caminhos de cada carro, para saber o caminho que o melhor irá percorrer no final
            melhorCaminho.append(procura[0])
            #Momento da atualização do custo consuante os lugares utilizados vs disponíveis
            #TO DO
            pesoLugaresUtilizados:float = 1.2 - pedido.numPassageiros/carro.lugares *0.2 #TO DO
            pesoDemora:float = 1 #TO DO

            custos[carro.id] += round(pesoLugaresUtilizados * pesoDemora * custoCarroAteCliente, 2)

        print("\n\n\n")
        print(custos)
        
        #Seleção do carro a utilizar, selecionando aquele com menor custo
        minimo = min(custos)
        idCarro = custos.index(minimo)
        carro = self.carros[idCarro]
        print ("\n"+"Id do carro selecionado:"+str(idCarro)+"; Custo:"+str(minimo))
        #print(carros[idCarro])

        #Atualização do percurso do carro e da sua distância ao próximo nó
        carro.percurso = melhorCaminho[idCarro]
        carro.distanciaAteProximoNo = self.grafo.get_edge(carro.posicao, carro.percurso[0])
        #print(carros[idCarro])
