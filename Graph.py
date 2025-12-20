import math
from queue import Queue
import heapq

import networkx as nx
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

from node import Node
from edge import Edge
from random import randint


class Graph:
    def __init__(self, directed=False):
        self.m_nodes = []
        self.m_directed = directed
        self.m_graph = {}  
        self.m_h = {}
        self.hCache = {}      
        self.velocidadeMedia = 0

    def __str__(self):
        out = ""
        for key in self.m_graph.keys():
            out += "node " + str(key) + ": " + str(self.m_graph[key]) + "\n"
        return out

    def get_node_by_name(self, name):
        for node in self.m_nodes:
            if node.m_name == name:
                return node
        return None

    def imprime_aresta(self):
        listaA = ""
        for nodo in self.m_graph.keys():
            for edge in self.m_graph[nodo]:
                listaA += f"{nodo} -> {edge.adjacente} dist:{edge.distancia} vel:{edge.velocidade}\n"
        return listaA
    
    def getRandomEdge(self,possivelCongestionamento):
        indice = possivelCongestionamento % len(self.m_nodes)
        nodo = self.m_nodes[indice]
        nome = nodo.getName()
        # lista de arestas
        arestas = self.m_graph[nome]
        # escolher aleatória
        edgeIndex = randint(0, len(arestas) - 1)
        edge = arestas[edgeIndex]
        return (edge,nome,edgeIndex)

    def add_edge(self, node1, node2, weight, velocidade, latitude1, longitude1, latitude2, longitude2):
        n1 = Node(node1, longitude1, latitude1)
        n2 = Node(node2, longitude2, latitude2)

        if n1 not in self.m_nodes:
            n1.setId(len(self.m_nodes))
            self.m_nodes.append(n1)
            self.m_graph[node1] = []
        else:
            n1 = self.get_node_by_name(node1)

        if n2 not in self.m_nodes:
            n2.setId(len(self.m_nodes))
            self.m_nodes.append(n2)
            self.m_graph[node2] = []
        else:
            n2 = self.get_node_by_name(node2)

        self.m_graph[node1].append(Edge(node2, weight, velocidade))

        if not self.m_directed:
            self.m_graph[node2].append(Edge(node1, weight, velocidade))

    def getNodes(self):
        return self.m_nodes

    def get_arc_dist(self, node1, node2):
        custoT = math.inf
        for edge in self.m_graph[node1]:
            if edge.adjacente == node2:
                custoT = edge.distancia
        return custoT
    
    def get_arc_time(self, node1, node2):
        custoT = math.inf
        for edge in self.m_graph[node1]:
            if edge.adjacente == node2:
                custoT = (edge.distancia/edge.velocidade) * 3600
        return custoT

    def calcula_distancia_from_path(self, caminho):
        custo = 0
        for i in range(len(caminho) - 1):
            custo += self.get_arc_dist(caminho[i], caminho[i+1])
        return custo
    
    def calcula_tempo_from_path(self, caminho):
        custo = 0
        for i in range(len(caminho) - 1):
            custo += self.get_arc_time(caminho[i], caminho[i+1])
        return custo


    def getNeighbours(self, nodo):
        lista = []
        for edge in self.m_graph[nodo]:
            tempo = (edge.distancia / edge.velocidade) * 3600
            lista.append((edge.adjacente, tempo))
        return lista

    def desenha(self):
        g = nx.Graph()
        for nodo in self.m_nodes:
            n = nodo.getName()
            g.add_node(n)
            for edge in self.m_graph[n]:
                g.add_edge(n, edge.adjacente, weight=edge.distancia)

        pos = nx.spring_layout(g)
        nx.draw_networkx(g, pos, with_labels=True, font_weight='bold')
        labels = nx.get_edge_attributes(g, 'weight')
        nx.draw_networkx_edge_labels(g, pos, edge_labels=labels)

        plt.draw()
        plt.show()



    def distanciaEquiretangular (self, lat1, lon1, lat2,lon2):
        R = 6371000  # raio médio da Terra em metros

        lat1 = math.radians(lat1)
        lat2 = math.radians(lat2)
        lon1 = math.radians(lon1)
        lon2 = math.radians(lon2)

        x = (lon2 - lon1) * math.cos((lat1 + lat2) / 2)
        y = (lat2 - lat1)

        return R * math.sqrt(x*x + y*y)
                

    def heuristica(self, lat1, lon1, lat2, lon2):
        distancia = self.distanciaEquiretangular(lat1,lon1,lat2,lon2)
        return distancia / self.velocidadeMedia 


    def getH(self, nodo, destino):
        key = (nodo,destino)
        if key in self.hCache:
            return self.hCache[key] 
        no = self.get_node_by_name(nodo)
        ne = self.get_node_by_name(destino)
        heuristica = self.heuristica(no.latitude, no.longitude, ne.latitude, ne.longitude)
        self.hCache[key] = heuristica
        # print("////////////////////////////")
        # print(nodo, no.latitude, no.longitude)
        # print(destino, ne.latitude, ne.longitude)
        # print("////////////////////////////")

        return heuristica

    

    def procura_aStar(self, start, end):
        openSet = set([start])
        closedSet = set()

        g = {start: 0}
        h = {start: self.getH(start, end)}
        f = {start: h[start]}

        parents = {start: None}

        pq = [(f[start], start)]

        expandedCount = 0   

        while openSet:
            _, n = heapq.heappop(pq)

            if n not in openSet:
                continue

            expandedCount += 1

            if n == end:
                path = []
                while n is not None:
                    path.append(n)
                    n = parents[n]
                path.reverse()
                print("A* - nós expandidos:", expandedCount)
                return (path, self.calcula_distancia_from_path(path), g[end])

            openSet.remove(n)
            closedSet.add(n)

            for (m, weight) in self.getNeighbours(n):

                if m in closedSet:
                    continue

                tentative_g = g[n] + weight

                if m not in openSet:
                    openSet.add(m)
                    parents[m] = n
                    g[m] = tentative_g
                    h[m] = self.getH(m, end)
                    f[m] = g[m] + h[m]
                    heapq.heappush(pq, (f[m], m))

                elif tentative_g < g[m]:
                    parents[m] = n
                    g[m] = tentative_g
                    f[m] = tentative_g + h[m]
                    heapq.heappush(pq, (f[m], m))

        print("A* - nós expandidos:", expandedCount)
        return None


    

    def procura_Dijkstra(self, start, end):
        dist = {node: float('inf') for node in self.m_graph.keys()}
        parent = {node: None for node in self.m_graph.keys()}
        dist[start] = 0

        pq = [(0, start)]

        expandedCount = 0  

        while pq:
            custo_atual, nodo_atual = heapq.heappop(pq)

            if custo_atual > dist[nodo_atual]:
                continue

            expandedCount += 1

            for edge in self.m_graph[nodo_atual]:
                tempo = (edge.distancia * 1000) / (edge.velocidade / 3.6)
                novo_custo = custo_atual + tempo

                if novo_custo < dist[edge.adjacente]:
                    dist[edge.adjacente] = novo_custo
                    parent[edge.adjacente] = nodo_atual
                    heapq.heappush(pq, (novo_custo, edge.adjacente))

        # Reconstruir caminho
        path = []
        if dist[end] < float('inf'):
            nodo = end
            while nodo is not None:
                path.append(nodo)
                nodo = parent[nodo]
            path.reverse()

        print("Dijkstra - nós expandidos:", expandedCount)
        return (path, self.calcula_distancia_from_path(path), dist[end] if path else None)


    
    #   Greedy
    def greedy(self, start, end):
        # open_list é uma lista de nodos visitados, mas com vizinhos
        # que ainda não foram todos visitados, começa com o  start
        # closed_list é uma lista de nodos visitados
        # e todos os seus vizinhos também já o foram
        open_list = set([start])
        closed_list = set([])
        expandedCount = 0

        # parents é um dicionário que mantém o antecessor de um nodo
        # começa com start
        parents = {}
        parents[start] = start

        while len(open_list) > 0:
            n = None
            # encontrar nodo com a menor heuristica
            for v in open_list:
                if n == None or self.getH(v,end) < self.getH(n,end):
                    n = v

            if n == None:
                print('Path does not exist!')
                return None

            expandedCount += 1
            # se o nodo corrente é o destino
            # reconstruir o caminho a partir desse nodo até ao start
            # seguindo o antecessor
            if n == end:
                reconst_path = []

                while parents[n] != n:
                    reconst_path.append(n)
                    n = parents[n]

                reconst_path.append(start)

                reconst_path.reverse()
                print("Greedy - nós expandidos:", expandedCount)
                return (reconst_path, self.calcula_distancia_from_path(reconst_path),self.calcula_tempo_from_path(reconst_path))
            # para todos os vizinhos  do nodo corrente

            for (m, weight) in self.getNeighbours(n):
                # Se o nodo corrente nao esta na open nem na closed list
                # adiciona-lo à open_list e marcar o antecessor
                if m not in open_list and m not in closed_list:
                    open_list.add(m)
                    parents[m] = n

            # remover n da open_list e adiciona-lo à closed_list
            # porque todos os seus vizinhos foram inspecionados
            open_list.remove(n)
            closed_list.add(n)
        print("Greedy - nós expandidos:", expandedCount)
        print('Path does not exist!')
        return None





    # def procura_BFS(self, start, end):
    #     # definir nodos visitados para evitar ciclos
    #     visited = set()
    #     fila = Queue()

    #     # adicionar o nodo inicial à fila e aos visitados
    #     fila.put(start)
    #     visited.add(start)

    #     # garantir que o start node nao tem pais...
    #     parent = dict()
    #     parent[start] = None

    #     path_found = False
    #     while not fila.empty() and path_found == False:
    #         nodo_atual = fila.get()
    #         if nodo_atual == end:
    #             path_found = True
    #         else:
    #             for (adjacente, peso) in self.m_graph[nodo_atual]:
    #                 if adjacente not in visited:
    #                     fila.put(adjacente)
    #                     parent[adjacente] = nodo_atual
    #                     visited.add(adjacente)

    #     # Reconstruir o caminho

    #     path = []
    #     if path_found:
    #         path.append(end)
    #         while parent[end] is not None:
    #             path.append(parent[end])
    #             end = parent[end]
    #         path.reverse()
    #         # funçao calcula custo caminho
    #         custo = self.calcula_distancia_from_path(path)
    #     return (path, custo)


    # def procura_DFS(self, start, end, path=[], visited=set()):
    #     path.append(start)
    #     visited.add(start)

    #     if start == end:
    #         # calcular o custo do caminho funçao calcula custo.
    #         custoT = self.calcula_distancia_from_path(path)
    #         return (path, custoT)
    #     for (adjacente, peso) in self.m_graph[start]:
    #         if adjacente not in visited:
    #             resultado = self.procura_DFS(adjacente, end, path, visited)
    #             if resultado is not None:
    #                 return resultado
    #     path.pop()  # se nao encontra remover o que está no caminho......
    #     return None
    
    #Devolve a aresta do nodo1 ao nodo2, se existir
    def get_edge(self, node1, node2) -> Edge | None:
        for edge in self.m_graph[node1]:
            if edge.adjacente == node2:
                return edge
        return None
