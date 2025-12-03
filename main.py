from Graph import Graph
from node import Node
from Pedidos import Pedido
from edge import Edge
import json
import re
from random import randint 


def main():
    g = Graph()
    gOriginal = Graph()
   
    with open("braga.json", "r", encoding="utf-8") as f:
        grafo_json = json.load(f)

    id_para_nome = {n["id"]: n["nome"] for n in grafo_json["nodes"]}
    id_para_coord = {n["id"]: (n["lat"], n["lon"]) for n in grafo_json["nodes"]}

    # def construir_indice_edges_nome(grafo_json):
    #     edgesHashTable = {}
    #     for e in grafo_json["edges"]:
    #         nome_origem = id_para_nome[e["origem"]]
    #         nome_destino = id_para_nome[e["destino"]]
    #         edgesHashTable[(nome_origem, nome_destino)] = e
    #     return edgesHashTable

    # edgesHashTable = construir_indice_edges_nome(grafo_json)

    for edge_json in grafo_json["edges"]:
        origem_nome = id_para_nome[edge_json["origem"]]
        destino_nome = id_para_nome[edge_json["destino"]]

        distancia = edge_json["distancia"]
        velocidade = edge_json["velocidade"]

        lat_origem, lon_origem = id_para_coord[edge_json["origem"]]
        lat_destino, lon_destino = id_para_coord[edge_json["destino"]]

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

        gOriginal.add_edge(
            origem_nome,
            destino_nome,
            distancia,
            velocidade,
            lat_origem,
            lon_origem,
            lat_destino,
            lon_destino
        )

    carros:list[dict] = []
    with open("carros.json", "r", encoding="utf-8") as f:
        carros_json = json.load(f)

    custos = []

    for carro in carros_json["carros"]:
        carros.append(carro)
        custos.append(0)

    saida = -1

    while saida != 0:
        pedido:Pedido = Pedido().pedidoRandom()
        print(str(pedido)+"\n")

        possivelCongestionamento = randint(1,25)

        # Remover congestionamento 16%
        if len(Edge.modifiedEdges) != 0:
            if True:  
                edge, origem, indexEdge = Edge.modifiedEdges.pop(randint(0, len(Edge.modifiedEdges)-1))
                g.m_graph[origem][indexEdge].cancelarCongestionamento(origem,indexEdge,gOriginal)


        # Gerar congestionamento 4%
        if possivelCongestionamento < 25:
            (edge,nome,edgeIndex) = g.getRandomEdge(possivelCongestionamento)
            # reduzir velocidade
            edge.congestionarEdge(nome,edgeIndex)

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
            input("prima enter para continuar")

        elif saida == 2:
            g.desenha()

        elif saida == 3:
            print(g.m_graph.keys())
            input("prima enter para continuar")

        elif saida == 4:
            print(g.imprime_aresta())
            input("prima enter para continuar")

        elif saida == 5:
            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            print(g.procura_BFS(inicio, fim))
            input("prima enter para continuar")

        elif saida == 6:
            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            print(g.procura_DFS(inicio, fim))
            input("prima enter para continuar")

        elif saida == 7:
            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            print(g.procura_aStar(inicio.strip(), fim.strip()))
            input("prima enter para continuar")

        elif saida == 8:
            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            print(g.greedy(inicio, fim))
            input("prima enter para continuar")

        elif saida == 9:
            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            print(g.procura_Dijkstra(inicio, fim))
            input("prima enter para continuar")

        elif saida == 10:
            inicio = pedido.origem
            fim = pedido.destino
            resultado = g.procura_aStar(inicio, fim)

            for index in range(len(custos)):
                custos[index] = resultado[1]

            # custo carro até cliente
            fim = inicio
            for carro in carros:
                inicio = carro["posicao"]
                custoCarroAteCliente = g.procura_aStar(inicio, fim)[1]

                (horas, minutos) = re.findall("\d+", pedido.horario)
                pesoLugaresUtilizados = 1.2 - pedido.numPassageiros/carro["lugares"] * 0.2
                pesoDemora = 1  

                custos[carro["id"]] += round(pesoLugaresUtilizados * pesoDemora * custoCarroAteCliente, 2)

            print("\n\n\n")
            print(custos)
            
            minimo = min(custos)
            idCarro = custos.index(minimo)
            print ("\n"+"Id do carro selecionado:"+str(idCarro)+"; Custo:"+str(minimo))

            carros[idCarro]["posicao"] = pedido.destino
            input("prima enter para continuar")

        else:
            print("you didn't add anything")
            input("prima enter para continuar")


if __name__ == "__main__":
    main()
