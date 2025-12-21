from Graph import Graph
from node import Node
from Pedidos import Pedido
from simulacao import simular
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

def load_or_download_graph(place_name="Braga, Portugal", file_path="braga.graphml"):
    if os.path.exists(file_path):
        G = ox.load_graphml(file_path)
    else:
        G = ox.graph_from_place(place_name, network_type="drive")
        ox.save_graphml(G, file_path)
    return G


def osmnx_to_graph(G, gTarget):
    num_velocidades = 0
    somatorio_velocidades = 0
    for u, v, data in G.edges(data=True):
        if "length" not in data:
            continue
        dist_km = data["length"] / 1000.0
        road = data["highway"]
        if road == "residential":
            vel = 45
        elif road == "primary":   
            vel = 60
        elif road == "motorway":
            vel = 80
        elif road == "motorway_link":
            vel = 45                
        else:
            vel = 50
         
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
        somatorio_velocidades += vel
        num_velocidades += 1
    
    return somatorio_velocidades/num_velocidades


def carregarGrafosSimulacao(g: Graph,gOriginal: Graph, grafo_json):

    id_para_nome = {n["id"]: n["nome"] for n in grafo_json["nodes"]}
    id_para_coord = {n["id"]: (n["lat"], n["lon"]) for n in grafo_json["nodes"]}
    num_velocidades = 0
    somatorio_velocidades = 0    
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
        num_velocidades += 1
        somatorio_velocidades += velocidade
    velocidadeMedia = math.floor(somatorio_velocidades/num_velocidades)
    g.velocidadeMedia = velocidadeMedia
    gOriginal.velocidadeMedia = velocidadeMedia
    

def main():
    g = Graph()
    gOriginal = Graph()
    gOSNX = Graph()
    
    loadOsnx = input("Pertende dar load do grafo realista(isto pode demorar algum tempo) y(Yes)/n(No): ")
    if loadOsnx == "y":
        G = load_or_download_graph()
        velocidadeMedia = osmnx_to_graph(G, gOSNX)
        # print(gOSNX.m_graph)    
        # print(velocidadeMedia)
        gOSNX.velocidadeMedia = math.floor(velocidadeMedia/3.6)

    with open("braga.json", "r", encoding="utf-8") as f:
        grafo_json = json.load(f)
    nomes = [n["nome"] for n in grafo_json["nodes"]]
    postos = [n["nome"] for n in grafo_json["nodes"] if n["tipo"] == "posto_gasolina"]

    carregarGrafosSimulacao(g,gOriginal,grafo_json)

    carros:list[dict] = []
    with open("carros.json", "r", encoding="utf-8") as f:
        carros_json = json.load(f)
        
    carros: list[Carro] = []
    with open("carros.json", "r", encoding="utf-8") as f:
        carros_json = json.load(f)
    for carro_dict in carros_json["carros"]:
        carros.append(Carro.from_dict(carro_dict))


    estado = Estado (g, gOriginal,carros,[], nomes, postos)
    #Para testar com um número diferente de carros
    carros2:list[Carro] = [(Carro (0, "Elétrico", 500, 500, "Parque de Estacionamento Central", 4, [], 0)),
#                           (Carro (1, "Combustão", 600, 600, "Parque do Braga Parque", 7, [], 0)),
 #                          (Carro (2, "Elétrico", 500, 500, "Parque do Braga Parque", 4, [], 0)),
  #                         (Carro (3, "Elétrico", 500, 500, "Parque de Estacionamento Central", 4, [], 0)),
   #                        (Carro (4, "Combustão", 700, 700, "Parque do Braga Parque", 7, [], 0)),
    #                       (Carro (5, "Combustão", 700, 700, "Parque do Braga Parque", 4, [], 0)),
     #                      (Carro (6, "Combustão", 700, 700, "Parque do Braga Parque", 4, [], 0)),
      #                     (Carro (7, "Elétrico", 500, 500, "Parque de Estacionamento Central", 4, [], 0)),
       #                    (Carro (8, "Elétrico", 2000, 2000, "Parque de Estacionamento Central", 30, [], 0)),#autocarro lol
                           ]



    rodada = 0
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
        print("11-Aleatorizar o estado inicial dos carros")
        print("0-Saír")

        saida = int(input("introduza a sua opcao-> "))

        if saida == 0:
            print("saindo.......")

        elif saida == 1:
            print(g.m_graph)
            input("prima enter para continuar")

        elif saida == 2:
            simular(g)
            #g.desenha()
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
                print(g.procura_aStar(inicio.strip(), fim.strip(),True))
            elif int(tipoGrafo) == 2:
                start = time.time()
                print(gOSNX.procura_aStar(inicio.strip(), fim.strip(),True))
                end = time.time()
                print("Tempo para encontrar melhor caminho A*:", end - start, "segundos ")

            input("prima enter para continuar")

        elif saida == 8:
            tipoGrafo = input("Grafo Normal: 1 ou Grafo de Braga Realista: 2\nOpção:")            

            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            if int(tipoGrafo) == 1:
                print(g.greedy(inicio.strip(), fim.strip(),True))
            elif int(tipoGrafo) == 2:
                start = time.time()
                print(gOSNX.greedy(inicio.strip(), fim.strip(),True))
                end = time.time()
                print("Tempo para encontrar melhor caminho Greedy:", end - start, "segundos ")

            input("prima enter para continuar")

        elif saida == 9:
            
            tipoGrafo = input("Grafo Normal: 1 ou Grafo de Braga Realista: 2\nOpção:")            

            inicio = input("Nodo inicial->")
            fim = input("Nodo final->")
            if int(tipoGrafo) == 1:
                print(g.procura_Dijkstra(inicio.strip(), fim.strip(),True))
            elif int(tipoGrafo) == 2:
                start = time.time()
                print(gOSNX.procura_Dijkstra(inicio.strip(), fim.strip(),True))
                end = time.time()
                print("Tempo para encontrar melhor caminho Dijkstra:", end - start, "segundos ")
            input("prima enter para continuar")

        elif saida == 10:
            i = 0
            rodada += 1
            while ( i < 86400):#86400 segundos => 24 horas
                estado.atualizaEstado()
                i += 1
                #time.sleep(1)
            print(" id | distanciaTotal | distanciaRestanteNow | segundosEmMovimento | %tempoEmMovimento")
            for carro in estado.carrosLivres+estado.carrosOcupados:
                print(
                    f"{carro.id:^4d}|"
                    f"{carro.distanciaPercorridaTotal:^16.4f}|"
                    f"{carro.distanciaRestante:^22.4f}|"
                    f"{carro.tempoEmMovimento:^21d}|"
                    f"{100*carro.tempoEmMovimento/(86400*rodada):>16.4f} %"
                )
            print ("Média da distância percorrida por pedido dos carros:\n"+str(estado.todasAsMediasPorId()))
            print (
                f"Número de pedidos perdidos: {estado.pedidosPerdidos}\n"
                f"Número de pedidos realizados: {estado.pedidosRealizados}\n"
                f"Percentagem de pedidos perdidos: {round(100*estado.pedidosPerdidos/(estado.pedidosRealizados+estado.pedidosPerdidos),5)}%"
                )
            #print ("Tempo atual: "+str(time.ctime(estado.tempo)))
        elif saida == 11:
            while estado.carrosOcupados != []:
                for carro in estado.carrosOcupados:
                    carro.insereCarroPorID(estado.carrosLivres)
                    estado.carrosOcupados.remove(carro)

            for carro in estado.carrosLivres:
                carro.aleatorizaPosicaoAutonomia(estado.nomesNodos)
            
            l = input("prima enter para continuar")
        else:
            print("you didn't add anything")
            input("prima enter para continuar")


if __name__ == "__main__":
    main()
