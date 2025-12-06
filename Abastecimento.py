from Graph import Graph
from Carro import Carro

class Abastecimento:

    def __init__(self, postos_abastecimento: list[str]):
        self.postos = postos_abastecimento

    #utilizar o distrak para calcular a menor distancia
    def distancia(self, g: Graph, origem: str, destino: str):
        
        resultado = g.procura_aStar(origem, destino)
        return resultado[1]

    def posto_mais_proximo(self, g: Graph, posicao_atual) -> tuple[str, float]:
        
        melhor_posto = None
        menor_dist = float("inf")

        for p in self.postos:
            d = g.procura_aStar(posicao_atual, p)
            if d[1] < menor_dist:
                menor_dist = d[1]
                melhor_posto = p
                caminho = d[0]

        return melhor_posto, menor_dist, caminho
    
    #VERIFICA SE ELE TEM GASOLINA SUFICIENTE PARA:
        #DISTANCIA TAXI AO CLIENTE + CLIENTE AO DESTINO + POSTO MAIS PROXIMO DE ONDE DEIXOU O CLIENTE + UM COEFICIENTE PARA PREVENIR
    def carro_gasolina_suficiente_viagem_posto(self, g:Graph, carro:dict, distanciaCarroaoCliente:float, distanciaClienteOrigemDestino:float, destinoCliente:str) -> bool:
        #distância até AO CLIENTE
        #distancia até ao posto de gasolina desde onde ele deixou o cliente (destino do cliente)
        posto, d_posto, caminho = self.posto_mais_proximo(g, destinoCliente)

        if carro["distanciaRestante"] >= distanciaClienteOrigemDestino + distanciaCarroaoCliente + d_posto + 30:
            return True
        else:
            return False
        
    def carro_gasolina_insuficiente_viagem (self, g:Graph, carro:dict, distanciaCarroaoCliente:float, distanciaClienteOrigemDestino:float, destinoCliente:str) -> bool:
        #distancia até ao posto de gasolina
        posto, d_posto, caminho = self.posto_mais_proximo(g, destinoCliente)


        distancia_total = distanciaClienteOrigemDestino + distanciaCarroaoCliente + d_posto + 30

        if (carro["distanciaRestante"] - distancia_total) <= distanciaCarroaoCliente + d_posto + 30:
            return True
        else:
            return False


    #Deve ser preciso alterar, mas acho que é isto
    def abastecer_se_preciso(self, g: Graph, carro: Carro):

        #distancia até ao posto de gasolina
        posto, d_posto, caminho = self.posto_mais_proximo(g, carro["posicao"])

        # Não consegue nem chegar ao posto? (improvável)
        if d_posto > carro.distanciaRestante:
            print(f"Carro {carro['id']} não consegue chegar ao posto {posto}")
            return float("inf")

        # 1. Vai até o posto
        carro.percurso = caminho
        if carro.percurso[0] == carro.nodoAtual : 
            carro.percurso.pop(0)
        else : #Erro!
            print("Nodo Atual != 1º passo do percurso calculado!!")
            print("Carro começou aqui -> "+str(carro.nodoAtual))
    
        aresta = g.get_edge(carro.nodoAtual, carro.percurso[0])

        if aresta == None :#Debugging
            print("\nnodo1= "+carro.nodoAtual+" e nodo2= "+carro.percurso[0])
            print("percurso: " + str(carro.percurso))
            #print("melhor caminho: " + str(melhorCaminho[indiceCarro]))
            #print("Pedido:\n"+str(pedido)+"\n")
            print("Carro:\n"+str(carro)+"\n")
        carro.distanciaAteProximoNodo = aresta[1]

        #A FUNCAO QUE CHAMA TEM DE FAZER ISTO
        # self.carrosOcupados.insert(carro.id, carro)
        # self.carrosLivres.pop(indiceCarro)
        #print("Carro selecionado para o pedido:\n"+str(self.carros[idCarro]))

        # 2. Abastece na totalidade
        carro.distanciaRestante = carro.distanciaMaxima


