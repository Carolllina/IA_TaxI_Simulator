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
            carro.atualizarCarro(self.grafo, 60)
    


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

        #print(custos)


        #Adição do custo do caminho entre a posição inicial do carro e a do cliente
        fim = inicio
        for carro in self.carros:
            #filtro de carros em uso / sem gasolina / demasiado pequenos -> um if?
            if (carro.livre() and carro.distanciaRestante > custos[carro.id] + 50): # 50km de margem, distancia do aStar vem em metros, logo => conversão
                
                inicio:str = carro.nodoAtual

                (caminho, custoCarroAteCliente, _) = self.grafo.procura_aStar(inicio, fim)
                if carro.distanciaRestante > custoCarroAteCliente + custos[carro.id] + 50:
                #Guardar uma lista dos caminhos de cada carro, para saber o caminho que o melhor irá percorrer no final
                    if caminho[0] != melhorCaminho[carro.id][0] and len(melhorCaminho[carro.id]) > 1:#Ter em causa o caso do carro começar já no nodo do cliente
                        melhorCaminho[carro.id] = caminho + melhorCaminho[carro.id][1:]
                    #Momento da atualização do custo consuante os lugares utilizados vs disponíveis
                    #TO DO
                    pesoLugaresUtilizados:float = 1.2 - pedido.numPassageiros/carro.lugares *0.2 #TO DO
                    pesoDemora:float = 1 #TO DO

                    custos[carro.id] += round(pesoLugaresUtilizados * pesoDemora * custoCarroAteCliente, 4)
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
            print ("Nenhum carro consegue satisfazer atualmente o pedido")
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

        if aresta == None :#Debugging do erro ... help 
            print("\nnodo1= "+carro.nodoAtual+" e nodo2= "+carro.percurso[0])
            print("percurso: " + str(carro.percurso))
            print("melhor caminho: " + str(melhorCaminho[idCarro]))
            print("Pedido:\n"+str(pedido)+"\n")
            print("Carro:\n"+str(carro)+"\n")
        carro.distanciaAteProximoNodo = aresta[1]
        carro.ultimoPedido = pedido
        print(self.carros[idCarro])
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
    
