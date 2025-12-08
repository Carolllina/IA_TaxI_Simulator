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

    nomes = [n["nome"] for n in grafo_json["nodes"]]
    postos = [n["nome"] for n in grafo_json["nodes"] if n["tipo"] == "posto_gasolina"]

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

    

    carros: list[Carro] = []
    with open("carros.json", "r", encoding="utf-8") as f:
        carros_json = json.load(f)

    for carro_dict in carros_json["carros"]:
        carros.append(Carro.from_dict(carro_dict))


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


    estado = Estado (g, carros,[], nomes, postos)

    rodada = 0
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
            l = input("prima enter para continuar")


if __name__ == "__main__":
    main()
