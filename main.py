from Graph import Graph
from node import Node
from Pedidos import Pedido
import json
import re
from random import randint 





def main():
    g = Graph()
   

    with open("braga.json", "r", encoding="utf-8") as f:
        grafo_json = json.load(f)

    id_para_nome = {n["id"]: n["nome"] for n in grafo_json["nodes"]}
    id_para_coord = {n["id"]: (n["lat"], n["lon"]) for n in grafo_json["nodes"]}

    def construir_indice_edges_nome(grafo_json):
        edgesHashTable = {}
        for e in grafo_json["edges"]:
            nome_origem = id_para_nome[e["origem"]]
            nome_destino = id_para_nome[e["destino"]]
            edgesHashTable[(nome_origem, nome_destino)] = e
        return edgesHashTable

    edgesHashTable = construir_indice_edges_nome(grafo_json)


    for edge in grafo_json["edges"]:
        origem_nome = id_para_nome[edge["origem"]]
        destino_nome = id_para_nome[edge["destino"]]
        distancia = edge["distancia"]
        velocidade = edge["velocidade"]
    
        lat_origem, lon_origem = id_para_coord[edge["origem"]]
        lat_destino, lon_destino = id_para_coord[edge["destino"]]

        g.add_edge(
            origem_nome,
            destino_nome,
            distancia,
            velocidade,
            lat_origem,
            lon_origem,
            lat_destino,
            lon_destino
        )
    carros:list[dict] = list()
    with open("carros.json", "r", encoding="utf-8") as f:
        carros_json = json.load(f)
    
    #Lista de custos para cada carro (o índice do custo é o id do carro)
    custos:list[(float)] = list()

    for carro in carros_json["carros"]:
        carros.append(carro)
        custos.append(0)
    



    

    saida = -1
    modifiedEdges = list()
    while saida != 0:
        pedido:Pedido = Pedido().pedidoRandom()
        print(str(pedido)+"\n")
        possivelCongestionamento = randint(1,25)
        if len(modifiedEdges) != 0:
            # 16% chance de acabar um congestionamento          
            # if(possivelCongestionamento > 20 and possivelCongestionamento < 25):
            if(True):

                edgeIndex = randint(0, len(modifiedEdges) - 1)            
                ((adj, dist, vel),origem,edgeIndexToModifie) = modifiedEdges[edgeIndex]
                normalVel = edgesHashTable[(origem, adj)]["velocidade"]
                g.m_graph[origem][edgeIndexToModifie] = (adj,dist,normalVel)
                modifiedEdges.pop(edgeIndex)

                    
                    
                     
        # 4% chance de haver um congestionamento podemos parameterizar esta percentagem  
        if(possivelCongestionamento == 25):                
            indice = possivelCongestionamento % len(g.m_nodes)
            nodo = g.m_nodes[indice]
            nome = nodo.getName()
    
            # lista de arestas do nodo
            arestas = g.m_graph[nome]
    
            # escolher uma aresta aleatória
            edgeIndex = randint(0, len(arestas) - 1)
                
            (adj, dist, vel) = arestas[edgeIndex]
            arestas[edgeIndex] = (adj, dist, vel / 2)
            modifiedEdges.append((arestas[edgeIndex],nome,edgeIndex))
        
        
        print("1-Imprimir Grafo")
        print("2-Desenhar Grafo")
        print("3-Imprimir  nodos de Grafo")
        print("4-Imprimir arestas de Grafo")
        print("5-BFS")
        print("6-DFS")
        print("7-A*")
        print("8-Gulosa")
        print("9-Dijkstra")
        print("10-Dijkstra do pedido")
        print("0-Saír")

        saida = int(input("introduza a sua opcao-> "))
        if saida == 0:
            print("saindo.......")
        elif saida == 1:
            print(g.m_graph)
            l = input("prima enter para continuar")
        elif saida == 2:
            g.desenha()
        elif saida == 3:
            print(g.m_graph.keys())
            l = input("prima enter para continuar")
        elif saida == 4:
            print(g.imprime_aresta())
            l = input("prima enter para continuar")
        elif saida == 5:
            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            print(g.procura_BFS(inicio, fim))
            l = input("prima enter para continuar")
        elif saida == 6:
            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            print(g.procura_DFS(inicio, fim))
            l = input("prima enter para continuar")
        elif saida == 7:
            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            print(g.procura_aStar(inicio.strip(), fim.strip()))
            l = input("prima enter para continuar")
        elif saida == 8:
            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            print(g.greedy(inicio, fim))
            l = input("prima enter para continuar")
        elif saida == 9:
            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            print(g.procura_Dijkstra(inicio, fim))
            l = input("prima enter para continuar")
        elif saida == 10:
            #Atualização dos custos, considerando apenas o caminho do cliente
            inicio = pedido.origem
            fim = pedido.destino
            resultado = g.procura_aStar(inicio, fim)
            #print(resultado)
            for index, custo in enumerate(custos):
                custos[index] = resultado[1]

            #Adição do custo do caminho entre a posição inicial do carro e a do cliente
            fim = inicio
            for carro in carros:
                #filtro de carros em uso / sem gasolina / demasiado pequenos -> um if?
                inicio:str = carro["posicao"]
                custoCarroAteCliente:float = g.procura_aStar(inicio, fim)[1]
                #Momento da atualização do custo consuante os lugares utilizados vs disponíveis
                #TO DO
                pesoLugaresUtilizados:float = 1.2 - pedido.numPassageiros/carro["lugares"] *0.2 #TO DO
                (horas, minutos) = re.findall("\d+",pedido.horario)
                pesoDemora:float = 1 #TO DO

                custos[carro["id"]] += round(pesoLugaresUtilizados * pesoDemora * custoCarroAteCliente, 2)

            print("\n\n\n")
            print(custos)
            
            #Seleção do carro a utilizar, selecionando aquele com menor custo
            minimo = min(custos)
            idCarro = custos.index(minimo)
            print ("\n"+"Id do carro selecionado:"+str(idCarro)+"; Custo:"+str(minimo))
            #print(carros[idCarro])

            #Atualização da posição atual do carro (assume teletransporte lol, sem conceito de tempo)
            carros[idCarro]["posicao"] = pedido.destino
            #print(carros[idCarro])
            l = input("prima enter para continuar")
        else:
            print("you didn't add anything")
            l = input("prima enter para continuar")


if __name__ == "__main__":
    main()
