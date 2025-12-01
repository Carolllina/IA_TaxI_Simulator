import pygame
import math
import json
import random
from Graph import Graph
from Pedidos import Pedido

# ------------------------------
# Configurações da tela
# ------------------------------
SCREEN_WIDTH, SCREEN_HEIGHT = 1800, 1100
NODE_RADIUS = 20
FPS = 10
VELOCIDADE_CARRO = 2  # pixels por frame

# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 100, 255)
GREEN = (0, 200, 0)
RED = (255, 50, 50)
GOLD = (255, 215, 0)
GRAY = (200, 200, 200)

# Inicializar Pygame
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Simulação de Táxis")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 20)

# ------------------------------
# Carregar carros do JSON
# ------------------------------
def carregar_carros(caminho="carros.json"):
    with open(caminho, "r", encoding="utf-8") as f:
        data = json.load(f)
    carros = []
    for c in data["carros"]:
        carros.append({
            "id": c["id"],
            "nome": f"Carro{c['id']}",
            "tipo": c["tipo"],
            "atual": c["posicao"],
            "x": 0,
            "y": 0,
            "destino": None,
            "caminho": [],
            "pedido": None,
            "lugares": c["lugares"],
            "ocupadoDurante": 0
        })
    return carros

# ------------------------------
# Gerar posições 2D para nós do grafo
# ------------------------------


def gerar_posicoes_geo(grafo):
    nodes = grafo.getNodes()

    # Extract lat/lon
    lats = [float(n.getLat()) for n in nodes]
    lons = [float(n.getLon()) for n in nodes]

    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)

    # Padding so nodes do not stick to borders
    margin = 50

    # Create scale factors
    scale_x = ((SCREEN_WIDTH - 2 * margin) / (max_lon - min_lon))
    scale_y = ((SCREEN_HEIGHT - 2 * margin) / (max_lat - min_lat))

    # Slight correction so map is proportionally correct
    scale = min(scale_x, scale_y)

    pos = {}
    for node in nodes:
        # Convert lat/lon → screen
        x = margin + (node.getLon() - min_lon) * scale
        y = SCREEN_HEIGHT - 5 * margin - (node.getLat() - min_lat) * scale
        pos[node.getName()] = (int(x), int(y))


    return pos


# ------------------------------
# Movimento suave do carro
# ------------------------------
#
#def mover_carro(carro, pos, destino_nome, tempo_multiplier):
 #   if destino_nome is None:
   #     return True
   # dx = pos[destino_nome][0] - carro["x"]
  #  dy = pos[destino_nome][1] - carro["y"]
   # dist = math.hypot(dx, dy)
   # if dist < VELOCIDADE_CARRO * tempo_multiplier:
    ##    carro["x"], carro["y"] = pos[destino_nome]
  #      return True
 #   carro["x"] += VELOCIDADE_CARRO * tempo_multiplier * dx / dist
  #  carro["y"] += VELOCIDADE_CARRO * tempo_multiplier * dy / dist
 #   return False

#
def mover_carro(carro, pos, destino_nome, vel,tempo_multiplier):
    if destino_nome is None:
        return True
   
    dx = pos[destino_nome][0] - carro["x"]
    dy = pos[destino_nome][1] - carro["y"]
    dist = math.hypot(dx, dy)

    if dist < (vel/ FPS) * tempo_multiplier:
        carro["x"], carro["y"] = pos[destino_nome]
        return True

    carro["x"] += (vel / FPS) * dx / dist
    carro["y"] += (vel / FPS) * dy / dist
    return False

# ------------------------------
# Simulação principal
# ------------------------------
def simular(grafo, max_pedidos=50, geracao_intervalo=9000):
    pos = gerar_posicoes_geo(grafo)
    carros=carregar_carros()

    # Barra de velocidade
    barra_x = 50         # posição inicial da barra no eixo X
    barra_y = 950        # posição vertical da barra
    barra_largura = 200  # largura total da barra
    barra_altura = 20
    barra_pos = 0.5      # posição relativa da barra (0 a 1)
   

    tempo_multiplier = 1.0  # 1.0 = tempo normal, 2.0 = 2x mais rápido, 0.5 = metade da velocidade
    tempo_min = 0.5
    tempo_max = 5.0
    barra_pos = (tempo_multiplier - tempo_min) / (tempo_max - tempo_min)

    # Carregar imagens das pessoas
    img_normal = pygame.image.load("pessoa_normal.png").convert_alpha()
    img_urgente = pygame.image.load("pessoa_urgente.png").convert_alpha()
    img_premium = pygame.image.load("pessoa_premium.png").convert_alpha()

    # Redimensionar para ficar pequeno (20x20, por exemplo)
    img_normal = pygame.transform.scale(img_normal, (70, 70))
    img_urgente = pygame.transform.scale(img_urgente, (70, 70))
    img_premium = pygame.transform.scale(img_premium, (70, 70))

    # Inicializar posição dos carros
    for carro in carros:
        carro["x"], carro["y"] = pos[carro["atual"]]

    pedidos = []
    ultimo_tempo_geracao = pygame.time.get_ticks()
    total_pedidos = 0

    clientes_ativos = []  # clientes que estão na origem e devem desaparecer ao embarcar
    clientes_desembarcando = []  # clientes que aparecem brevemente no destino

    running = True 
    arrastando=False

    while running:
        screen.fill(WHITE)
       

        indicador_x = barra_x + int(barra_pos * barra_largura)
        indicador_rect = pygame.Rect(indicador_x - 5, barra_y - 5, 10, barra_altura + 10)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Só ativa arrastar se clicar NO INDICADOR VERDE
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if indicador_rect.collidepoint(event.pos):
                    arrastando = True

            elif event.type == pygame.MOUSEBUTTONUP:
                arrastando = False

            # Só move se estiver a arrastar e o clique tiver sido no verde
            elif event.type == pygame.MOUSEMOTION and arrastando:
                mouse_x, _ = event.pos

                # limitar posição à largura da barra
                mouse_x = max(barra_x, min(barra_x + barra_largura, mouse_x))

                # converter para posição relativa
                barra_pos = (mouse_x - barra_x) / barra_largura

                # converter para passos de 0.5
                num_passos = round(barra_pos * ((tempo_max - tempo_min) / 0.1))
                tempo_multiplier = tempo_min + num_passos * 0.1

                # recalcular barra_pos para manter alinhado
                barra_pos = (tempo_multiplier - tempo_min) / (tempo_max - tempo_min)

        pygame.draw.rect(screen, (180, 180, 180), (barra_x, barra_y, barra_largura, barra_altura))
        indicador_x = barra_x + int(barra_pos * barra_largura)
        pygame.draw.rect(screen, (50, 150, 50), (indicador_x-5, barra_y-5, 10, barra_altura+10))
        screen.blit(font.render(f"Velocidade: {tempo_multiplier:.1f}x", True, (0, 0, 0)), (barra_x, barra_y - 25))


        agora = pygame.time.get_ticks()
        # --- Gerar pedidos dinamicamente ---
        if agora - ultimo_tempo_geracao >= geracao_intervalo / tempo_multiplier and total_pedidos < max_pedidos:
            novo_pedido = Pedido().pedidoRandom()
            pedidos.append(novo_pedido)
            clientes_ativos.append({"pedido": novo_pedido, "timer": 0})
            ultimo_tempo_geracao = agora
            total_pedidos += 1

        # --- Desenhar arestas ---
        for nodo in grafo.getGraph():
            for adj,dist, vel in grafo.getGraph()[nodo]:

                # Escolher cor pela velocidade
                if vel <= 20:
                    cor = (255, 0, 0)          # vermelho
                elif vel <= 40:
                    cor = (255, 165, 0)        # laranja
                else:
                    cor = (0, 180, 0)          # verde

                largura = 6  # mesma largura para todas

                pygame.draw.line(screen, cor, pos[nodo], pos[adj], largura)



        # --- Desenhar nós ---
        for nodo, (x, y) in pos.items():
            pygame.draw.circle(screen,(0,0,156), (x, y), NODE_RADIUS)
            screen.blit(font.render(nodo, True, BLACK), ( x-NODE_RADIUS, y + NODE_RADIUS+ 10 ))

        # --- Atualizar carros ---
        for carro in carros:
            # Se não tem pedido, pegar um da lista
            if carro["pedido"] is None and pedidos:
                pedido = pedidos.pop(0)
                carro["pedido"] = pedido
                caminho=grafo.procura_Dijkstra(carro['atual'],pedido.getOrigem())[0]
                caminho.extend(grafo.procura_Dijkstra(pedido.getOrigem(), pedido.getDestino())[0])
                carro["caminho"] = caminho
                # Guardar pares (nóAtual, nóSeguinte, velocidade)
                carro["caminho_detalhes"] = []
               
                for i in range(len(caminho)-1):
                    a = caminho[i]
                    b = caminho[i + 1]

                    # Buscar velocidade real da aresta
                    for adj, dist, vel in grafo.getGraph()[a]:
                        if adj == b:
                            # Guarda (nodeAtual, nodeSeguinte, velocidade)
                            carro["caminho_detalhes"].append((a, b, vel))
                            break


                carro["destino"] = caminho[1] if len(caminho) > 1 else caminho[0]

                # Adicionar à lista de desembarque
                clientes_desembarcando.append({"pedido": pedido, "timer": 0})

                

            # Mover carro
            if carro["caminho"]:
                destino_nome = carro["caminho"][0]
               # Determinar velocidade real desta aresta
                if carro["caminho_detalhes"]:
                    a, b, vel = carro["caminho_detalhes"][0]   # vel está em m/s
                    
                chegou = mover_carro(carro, pos, destino_nome, vel, tempo_multiplier)

                if chegou:
                    carro["atual"] = destino_nome
                    # Se o carro chegou na origem do pedido → embarcar cliente
                    if carro["pedido"] is not None:
                        pedido = carro["pedido"]
                        if carro["atual"] == pedido.getOrigem():
                            clientes_ativos = [c for c in clientes_ativos if c["pedido"] != pedido]
                    carro["caminho"].pop(0)
                    if carro["caminho_detalhes"]:
                        carro["caminho_detalhes"].pop(0)
                    if carro["caminho"] == []:
                        carro["pedido"] = None
                        carro["destino"] = None

            # Desenhar carro
            if carro["tipo"] == "Elétrico":
                carro_img = pygame.image.load("carro_eletrico.png").convert_alpha()
            else:
                carro_img = pygame.image.load("carro_combustao.png").convert_alpha()
            carro_img = pygame.transform.scale(carro_img, (70, 70))
            rect = carro_img.get_rect(center=(int(carro["x"]), int(carro["y"])))
            screen.blit(carro_img, rect)
            

        # --- Desenhar clientes ativos (na origem) ---
        for cliente in clientes_ativos:
            pedido = cliente["pedido"]
            x, y = pos[pedido.getOrigem()]

            # Selecionar imagem conforme prioridade
            img = {
                "normal": img_normal,
                "urgente": img_urgente,
                "premium": img_premium
            }[pedido.getPrioridade()]

            rect = img.get_rect(center=(x, y-30))
            screen.blit(img, rect)


        # --- Desenhar clientes desembarcando ---
        for cliente in clientes_desembarcando:
            cliente["timer"] += 1
            if cliente["timer"] < FPS * 3:  # aparece 1 segundo
                pedido = cliente["pedido"]
                x, y = pos[pedido.origem]
                    # Escolher imagem correta
                img = {
                    "normal": img_normal,
                    "urgente": img_urgente,
                    "premium": img_premium
                }[pedido.prioridade]
                # Centrar a imagem na posição (x, y)
                rect = img.get_rect(center=(x, y-30))
                # Desenhar
                screen.blit(img, rect)
            else:
                clientes_desembarcando.remove(cliente)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
