from Graph import Graph
from node import Node
from Pedidos import Pedido
from edge import Edge
from Estado import Estado
from Carro import Carro
import json
import time
import re
from random import randint 
import math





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

    
    #Lista de custos para cada carro (o índice do custo é o id do carro)
    custos:list[(float)] = list()

    carros: list[Carro] = []
    with open("carros.json", "r", encoding="utf-8") as f:
        carros_json = json.load(f)

    for carro_dict in carros_json["carros"]:
        carros.append(Carro.from_dict(carro_dict))
        custos.append(0)

    #Para testar só com 1 carro
    carros2:list[Carro] = [(Carro (0, "Combustão", 500, 500, "Parque de Estacionamento Central", 4, [], 0))]


    estado = Estado (g, gOriginal,carros,[])


    saida = -1

    while saida != 0:
        # pedido:Pedido = Pedido().pedidoRandom()
        # print(str(pedido)+"\n")


        print("1-Imprimir Grafo")
        print("2-Desenhar Grafo")
        print("3-Imprimir  nodos de Grafo")
        print("4-Imprimir arestas de Grafo")
        print("5-BFS")
        print("6-DFS")
        print("7-A*")
        print("8-Gulosa")
        print("9-Dijkstra")
        print("10-Passar tempo no estado")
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
            continua = True
            while (continua):
                continua = estado.atualizaEstado()
                # time.sleep(1)
            for carro in estado.carrosLivres:
                print (carro.distanciaPercorridaTotal)
                print (carro.distanciaRestante)
                print (carro.tempoEmServico)
            print (estado.todasAsMediasPorId())
        else:
            print("you didn't add anything")
            input("prima enter para continuar")


if __name__ == "__main__":
    main()
