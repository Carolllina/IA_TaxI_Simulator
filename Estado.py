import sys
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
        melhorCaminho:list[list[(str)]] = list()  

        #Atualização dos custos, considerando apenas o caminho do cliente
        inicio = pedido.origem 
        fim = pedido.destino
        resultado = self.grafo.procura_aStar(inicio, fim)
        #print(resultado)
        for carro in self.carros:
            custos.append(resultado[1])
            melhorCaminho.append(resultado[0])

        print(custos)


        #Adição do custo do caminho entre a posição inicial do carro e a do cliente
        fim = inicio
        for carro in self.carros:
            #filtro de carros em uso / sem gasolina / demasiado pequenos -> um if?
            if (carro.percurso == [] and custos[carro.id]*0.001 + 50 < carro.distanciaRestante): # 50km de margem, distancia do aStar vem em metros, logo => conversão
                
                inicio:str = carro.nodoAtual

                procura = self.grafo.procura_aStar(inicio, fim)
                custoCarroAteCliente:float = procura[1]
                #Guardar uma lista dos caminhos de cada carro, para saber o caminho que o melhor irá percorrer no final
                if procura[0][0] != melhorCaminho[carro.id][0]:#Ter em causa o caso do carro começar já no nodo do cliente
                    melhorCaminho[carro.id] = procura[0] + melhorCaminho[carro.id]                    
                #Momento da atualização do custo consuante os lugares utilizados vs disponíveis
                #TO DO
                pesoLugaresUtilizados:float = 1.2 - pedido.numPassageiros/carro.lugares *0.2 #TO DO
                pesoDemora:float = 1 #TO DO

                custos[carro.id] += round(pesoLugaresUtilizados * pesoDemora * custoCarroAteCliente, 2)
            else:
                custos[carro.id] = sys.maxsize
        print("\n\n\n")
        print(custos)
        
        #Seleção do carro a utilizar, selecionando aquele com menor custo
        minimo = min(custos)
        idCarro = custos.index(minimo)
        carro = self.carros[idCarro]
        print ("\n"+"Id do carro selecionado:"+str(idCarro)+"; Custo:"+str(minimo))
        #print(carros[idCarro])

        #Atualização do percurso do carro e da sua distância ao próximo nó
        if (melhorCaminho[idCarro][0] == melhorCaminho[idCarro][1]):
            carro.percurso = melhorCaminho[idCarro][2:]
        else :
            carro.percurso = melhorCaminho[idCarro][1:]
        
        aresta = self.grafo.get_edge(carro.nodoAtual, carro.percurso[0])

        if aresta == None :#Debugging do erro ... help 
            print("\nnodo1= "+carro.nodoAtual+" e nodo2= "+carro.percurso[0])
            print("percurso: " + str(carro.percurso))
            print("melhor caminho: " + str(melhorCaminho[idCarro]))
            print("Pedido:\n"+str(pedido)+"\n")
            print("Carro:\n"+str(carro)+"\n")
        carro.distanciaAteProximoNodo = aresta[1]
        #print(carros[idCarro])


    #Verifica se os carros estão todos ocupados
    def todosCarrosOcupados(self):
        ocupados : bool = True
        for carro in self.carros:
            if carro.livre():
                ocupados = False
                break
        return ocupados
