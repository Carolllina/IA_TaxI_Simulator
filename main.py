from Graph import Graph
from node import Node
from Pedidos import Pedido
from Estado import Estado
from Carro import Carro
import json
import time
import re
import math





def main():
    g = Graph()
   

    with open("braga.json", "r", encoding="utf-8") as f:
        grafo_json = json.load(f)

    id_para_nome = {n["id"]: n["nome"] for n in grafo_json["nodes"]}
    id_para_coord = {n["id"]: (n["lat"], n["lon"]) for n in grafo_json["nodes"]}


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

    
    #Lista de custos para cada carro (o índice do custo é o id do carro)
    custos:list[(float)] = list()

    carros: list[Carro] = []
    with open("carros.json", "r", encoding="utf-8") as f:
        carros_json = json.load(f)

    for carro_dict in carros_json["carros"]:
        carros.append(Carro.from_dict(carro_dict))
        custos.append(0)

    #Para testar só com 1 carro
    carros2:list[Carro] = [(Carro (0, "Elétrico", 500, 500, "Parque de Estacionamento Central", 4, [], 0)),
                           (Carro (1, "Elétrico", 600, 600, "Parque do Braga Parque", 4, [], 0)),
                           (Carro (2, "Elétrico", 500, 500, "Parque do Braga Parque", 4, [], 0)),
                           (Carro (3, "Elétrico", 500, 500, "Parque de Estacionamento Central", 4, [], 0)),
                           (Carro (4, "Elétrico", 700, 700, "Parque do Braga Parque", 7, [], 0)),
                           (Carro (5, "Elétrico", 500, 500, "Parque de Estacionamento Central", 4, [], 0))]


    estado = Estado (g, carros2,[])


    saida = -1
    while saida != 0:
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
        print("11-Aleatorizar o estado inicial dos carros")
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
            print(g.procura_aStar(inicio, fim))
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
            i = 0
            while ( i < 86400):
                estado.atualizaEstado()
                i += 1
                #time.sleep(1)
            print(" id | distanciaTotal | distanciaRestanteNow | segundosEmMovimento")
            for carro in estado.carrosLivres+estado.carrosOcupados:
                print(
                    f"{carro.id:^4d}|"
                    f"{carro.distanciaPercorridaTotal:^16.4f}|"
                    f"{carro.distanciaRestante:^22.4f}|"
                    f"{carro.tempoEmMovimento:^20d}"
                )
            print ("Média da distância percorrida por pedido dos carros:\n"+str(estado.todasAsMediasPorId()))
            print ("Número de pedidos perdidos: "+str(estado.pedidosPerdidos))
            print ("Número de pedidos realizados: "+str(estado.pedidosRealizados))
        elif saida == 11:
            for carro in estado.carrosOcupados:
                carro.insereCarroPorID(estado.carrosLivres)
                estado.carrosOcupados.pop(estado.carrosOcupados.index(carro))

            for carro in estado.carrosLivres:
                carro.aleatorizaPosicaoAutonomia(estado.getNodeNames())
            
            l = input("prima enter para continuar")
        else:
            print("you didn't add anything")
            l = input("prima enter para continuar")


if __name__ == "__main__":
    main()
