from Graph import Graph
from Carro import Carro

class Abastecimento:

    def __init__(self, postos_abastecimento: list[str]):
        self.postos = postos_abastecimento

    #utilizar o distrak para calcular a menor distancia
    def distancia(self, g: Graph, origem: str, destino: str):
        
        resultado = g.procura_aStar(origem, destino)
        return resultado[1]

    def posto_mais_proximo(self, g: Graph, posicao_atual, algoritmoProcura) -> tuple[str, float]:
        
        melhor_posto = None
        menor_dist = float("inf")

        for p in self.postos:
            d = algoritmoProcura(posicao_atual, p)
            if d[1] < menor_dist:
                menor_dist = d[1]
                melhor_posto = p
                caminho = d[0]

        return melhor_posto, menor_dist, caminho
    
    #VERIFICA SE ELE TEM GASOLINA SUFICIENTE PARA:
        #DISTANCIA TAXI AO CLIENTE + CLIENTE AO DESTINO + POSTO MAIS PROXIMO DE ONDE DEIXOU O CLIENTE + UM COEFICIENTE PARA PREVENIR
    def carro_gasolina_suficiente_viagem_posto(self, g:Graph, carro:Carro, distanciaCarroaoCliente:float, distanciaClienteOrigemDestino:float, destinoCliente:str,algoritmoProcura) -> bool:
        #distância até AO CLIENTE
        #distancia até ao posto de gasolina desde onde ele deixou o cliente (destino do cliente)
        posto, d_posto, caminho = self.posto_mais_proximo(g, destinoCliente, algoritmoProcura)

        if carro.distanciaRestante >= distanciaClienteOrigemDestino + distanciaCarroaoCliente + d_posto + 30:
            return True
        else:
            return False
        
    def carro_gasolina_insuficiente_viagem (self, g:Graph, carro:Carro, distanciaCarroaoCliente:float, distanciaClienteOrigemDestino:float, destinoCliente:str,algoritmoProcura) -> bool:
        #distancia até ao posto de gasolina
        posto, d_posto, caminho = self.posto_mais_proximo(g, destinoCliente, algoritmoProcura)


        distancia_total = distanciaClienteOrigemDestino + distanciaCarroaoCliente + d_posto + 30

        if (carro.distanciaRestante - distancia_total) <= distanciaCarroaoCliente + d_posto + 30:
            return True
        else:
            return False


    def carro_gasolina_insuficiente_continuar_apos_viagem (self, g:Graph, carro:Carro, distanciaCarroaoCliente:float, distanciaClienteOrigemDestino:float, destinoCliente:str,algoritmoProcura) -> bool:
        posto, d_posto, caminho = self.posto_mais_proximo(g, destinoCliente, algoritmoProcura)

        distancia_total = distanciaClienteOrigemDestino + distanciaCarroaoCliente + d_posto + 30
        distancia_restante_apos_viagem = carro.distanciaRestante - distancia_total
        
        #ficou com menos de 10% do depósito mas consegue fazer a viagem
        if distancia_restante_apos_viagem <= carro.distanciaMaxima*0.10 and distancia_restante_apos_viagem > 0 :
            return True
        else:
            return False

    #Deve ser preciso alterar, mas acho que é isto
    def abastecer_carro(self, g: Graph, carro: Carro,algoritmoProcura):

        #distancia até ao posto de gasolina
        if carro.percurso == []:
            posto, d_posto, caminho = self.posto_mais_proximo(g, carro.nodoAtual, algoritmoProcura)
        else:
            posto, d_posto, caminho = self.posto_mais_proximo(g, carro.percurso[-1], algoritmoProcura)
            

        # Não consegue nem chegar ao posto? (improvável)
        if d_posto > carro.distanciaRestante:
            print(f"Carro {carro.id} não consegue chegar ao posto {posto}")
            carro.distanciaRestante = 30 #O condutor utilizou um garrafão que tinha na bagageira para emergencias ... é necessário algo para lidar com esta excepção
            #return float("inf")

        # 1. Vai até o posto
        print ("caminho até ao posto encontrado = "+str(caminho))
        carro.recebePercurso(caminho, g)
        carro.alteraReabastecer()
        print("O carro "+str(carro.id)+" deve ter tido o seu 'reabastecer' alterado")
        return d_posto
        #A FUNCAO QUE CHAMA TEM DE FAZER ISTO
        # self.carrosOcupados.insert(carro.id, carro)
        # self.carrosLivres.pop(indiceCarro)

        # 2. Abastece na totalidade
        #carro.distanciaRestante = carro.distanciaMaxima


