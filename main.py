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
import os
import osmnx as ox




def main():
    g = Graph()
    gOriginal = Graph()
    gOSNX = Graph()
    
    

    def load_or_download_graph(place_name="Braga, Portugal", file_path="braga.graphml"):
        if os.path.exists(file_path):
            G = ox.load_graphml(file_path)
        else:
            G = ox.graph_from_place(place_name, network_type="drive")
            ox.save_graphml(G, file_path)
        return G



    def osmnx_to_graph(G, gTarget):
        for u, v, data in G.edges(data=True):
            if "length" not in data:
                continue
            dist_km = data["length"] / 1000.0

            vel = 40

            lat1 = G.nodes[u].get("y")
            lon1 = G.nodes[u].get("x")
            lat2 = G.nodes[v].get("y")
            lon2 = G.nodes[v].get("x")

            # add edge
            gTarget.add_edge(
                str(u), str(v),
                dist_km,
                vel,
                lat1, lon1,
                lat2, lon2
            )

    G = load_or_download_graph()
    osmnx_to_graph(G, gOSNX)

    # print(gOSNX.m_graph)    
   

   
    with open("braga.json", "r", encoding="utf-8") as f:
        grafo_json = json.load(f)

    id_para_nome = {n["id"]: n["nome"] for n in grafo_json["nodes"]}
    id_para_coord = {n["id"]: (n["lat"], n["lon"]) for n in grafo_json["nodes"]}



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
        print("8-Greedy")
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
            tipoGrafo = input("Grafo Normal: 1 ou Grafo de Braga Realista: 2\nOpção:")            

            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            if int(tipoGrafo) == 1:
                print(g.procura_aStar(inicio.strip(), fim.strip()))
            elif int(tipoGrafo) == 2:
                start = time.time()
                print(gOSNX.procura_aStar(inicio.strip(), fim.strip()))
                end = time.time()
                print("Tempo para encontrar melhor caminho A*:", end - start, "segundos ")

            input("prima enter para continuar")

        elif saida == 8:
            tipoGrafo = input("Grafo Normal: 1 ou Grafo de Braga Realista: 2\nOpção:")            

            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            if int(tipoGrafo) == 1:
                print(g.greedy(inicio.strip(), fim.strip()))
            elif int(tipoGrafo) == 2:
                start = time.time()
                print(gOSNX.greedy(inicio.strip(), fim.strip()))
                end = time.time()
                print("Tempo para encontrar melhor caminho Greedy:", end - start, "segundos ")

            input("prima enter para continuar")

        elif saida == 9:
            
            tipoGrafo = input("Grafo Normal: 1 ou Grafo de Braga Realista: 2\nOpção:")            

            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            if int(tipoGrafo) == 1:
                print(g.procura_Dijkstra(inicio.strip(), fim.strip()))
            elif int(tipoGrafo) == 2:
                start = time.time()
                print(gOSNX.procura_Dijkstra(inicio.strip(), fim.strip()))
                end = time.time()
                print("Tempo para encontrar melhor caminho Dijkstra:", end - start, "segundos ")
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
