import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame
import json
from Graph import Graph
from Pedidos import Pedido
from Estado import Estado
from Carro import Carro
from random import randint 

# ------------------------------
# Configurações da tela
# ------------------------------
SCREEN_WIDTH, SCREEN_HEIGHT = 1900, 1100
SIDEBAR_WIDTH = 500
SIM_WIDTH = SCREEN_WIDTH - SIDEBAR_WIDTH

NODE_RADIUS = 20
FPS = 10
VELOCIDADE_CARRO = 5  # pixels por frame
SCROLL_SPEED = 20

# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (141, 198, 255)
GREEN = (0, 200, 0)
RED = (255, 50, 50)
GOLD = (255, 215, 0)
GRAY = (237, 237, 237)


def init_pygame():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Simulação de Táxis")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 20)
    return screen, clock, font


def criar_estado(grafo):
    carros = carregar_carros()
    pedidos = []
    nomes = [n.getName() for n in grafo.getNodes()]
    postos = ["Posto Galp Avenida", "Posto Repsol Variante"]  

    return Estado(
        g=grafo,
        carros=carros,
        pedidos=pedidos,
        nomes=nomes,
        postos=postos
    )


def inicializar_posicoes_carros(estado, pos):
    for carro in estado.carrosLivres + estado.carrosOcupados:
        carro.x, carro.y = pos[carro.nodoAtual]


def atualizar_visual_carro(carro, pos, grafo):
    
    # Calcula x,y  a partir de:
    # - nodoAtual
    # - percurso
    # - distanciaAteProximoNodo
    

    # Se o carro está parado num nodo
    if not carro.percurso or carro.distanciaAteProximoNodo == 0:
        carro.x, carro.y = pos[carro.nodoAtual]
        return

    origem = carro.nodoAtual
    destino = carro.percurso[0]

    # Segurança
    if origem not in pos or destino not in pos:
        carro.x, carro.y = pos.get(origem, (0, 0))
        return

    # Obter distância total da aresta
    dist_total = None
    for edge in grafo.m_graph.get(origem, []):
        if edge.adjacente == destino:
            dist_total = edge.distancia
            break

    # Se não encontrou a aresta
    if dist_total is None or dist_total == 0:
        carro.x, carro.y = pos[origem]
        return

    # Fração já percorrida
    progresso = 1 - (carro.distanciaAteProximoNodo / dist_total)
    progresso = max(0.0, min(1.0, progresso))

    x0, y0 = pos[origem]
    x1, y1 = pos[destino]

    carro.x = x0 + progresso * (x1 - x0)
    carro.y = y0 + progresso * (y1 - y0)





def carregar_carros(caminho="carros.json"):
    with open(caminho, "r", encoding="utf-8") as f:
        data = json.load(f)

    carros: list[Carro] = []

    for c in data["carros"]:
        carro = Carro.from_dict(c)
        quantidadeCombustivel = randint(15,70)
        carro.distanciaRestante *= (quantidadeCombustivel/100)
        # Atributos para a parte visual
        carro.x = 0.0
        carro.y = 0.0
        carro.velocidadeAtual = 0.0

        carros.append(carro)

    return carros


def gerar_posicoes_geo(grafo):
    nodes = grafo.getNodes()

    lats = [float(n.getLat()) for n in nodes]
    lons = [float(n.getLon()) for n in nodes]

    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)

    margin = 50

    scale_x = ((SIM_WIDTH - 2 * margin) / (max_lon - min_lon))
    scale_y = ((SCREEN_HEIGHT - 2 * margin) / (max_lat - min_lat))

    scale = min(scale_x, scale_y)

    pos = {}
    #Converter a longitude e latitude  em coordenadas x e y
    for node in nodes:
        x = margin + (node.getLon() - min_lon) * scale
        y = SCREEN_HEIGHT - 5 * margin - (node.getLat() - min_lat) * scale
        pos[node.getName()] = (int(x), int(y))


    return pos



def atualizar_estado_visual_pedidos(estado, tempo_logico):
    for carro in estado.carrosOcupados:

        # Novo pedido: inicializa visual
        if (
            carro.ultimoPedido is not None
            and (
                not hasattr(carro, "pedidoVisual")
                or carro.pedidoVisual is None
                or carro.pedidoVisual != carro.ultimoPedido
            )
        ):
            carro.pedidoVisual = carro.ultimoPedido
            carro.estadoVisual = "espera"
            carro.tempoEntregaVisual = None


        pedido = carro.pedidoVisual

        if carro.estadoVisual == "espera" and carro.nodoAtual == pedido.origem:
            carro.estadoVisual = "em_viagem"
        elif (len(carro.percurso) == 0 ):
            if (carro.reabastecer > 0):
                continue
            else:
                carro.estadoVisual = "entregue"
                carro.tempoEntregaVisual = tempo_logico            
                
                

        elif (
            carro.estadoVisual == "em_viagem"
            and carro.nodoAtual == pedido.destino or (carro.percurso[0]==pedido.destino and carro.distanciaAteProximoNodo<0.01)
        ):
            carro.estadoVisual = "entregue"
            carro.tempoEntregaVisual = tempo_logico

        for carro in estado.carrosOcupados + estado.carrosLivres:
            if (
                hasattr(carro, "estadoVisual")
                and carro.estadoVisual == "entregue"
                and tempo_logico - carro.tempoEntregaVisual >= 20
            ):
                carro.pedidoVisual = None
                carro.estadoVisual = None
                carro.tempoEntregaVisual = None



def desenhar_pessoas(screen, estado, pos, imagens):
    for carro in estado.carrosOcupados + estado.carrosLivres:

        if not hasattr(carro, "pedidoVisual"):
            continue

        pedido = carro.pedidoVisual
        estadoVisual = getattr(carro, "estadoVisual", None)

        if not pedido or not estadoVisual:
            continue

        if estadoVisual == "espera":
            x, y = pos[pedido.origem]

        elif estadoVisual == "entregue":
            x, y = pos[pedido.destino]

        else:
            continue  

        img = imagens[pedido.prioridade]
        screen.blit(img, img.get_rect(center=(x, y - 30)))



def desenharStats(screen, estado: Estado,font):
    START_X = SIM_WIDTH + 20
    START_Y = 60
    COL_GAP = 12
    ROW_HEIGHT = 20
    NUM_COLS = 2
    COL_WIDTH = (SIDEBAR_WIDTH - 40 - COL_GAP) // NUM_COLS
    info_items = [
        ("Pedidos perdidos", estado.pedidosPerdidos),
        ("Ocupação da frota (%)", estado.getTaxaOcupacaoAtual()),
        ("Km sem clientes", f"{estado.kmPercorridosSemPassageiros:.2f}"),
        ("Emissões de CO2 (kg)", estado.getEmissoesTotais()),
        ("Custo operacional total ($)", f"{estado.custoOperacional:.2f}")
    ]

    for nome, alg in estado.algoritmos.items():
        if alg["contador"] > 0:
            info_items.append(
                (f"{nome} avg (ms)", f"{alg['media']*1000:.2f}")
            )

    for i, (label, value) in enumerate(info_items):
        col = i % NUM_COLS
        row = i // NUM_COLS

        x = START_X + col * (COL_WIDTH + COL_GAP)
        y = START_Y + row * ROW_HEIGHT

        texto = f"{label}: {value}"
        screen.blit(font.render(texto, True, BLACK), (x, y))


def simular(grafo):
    screen, clock, font = init_pygame()
    tempo_logico = 0.0

    pos = gerar_posicoes_geo(grafo)
    estado = criar_estado(grafo)
    inicializar_posicoes_carros(estado, pos)

    # Load das imagens 
    carro_eletrico_img = pygame.transform.scale(
        pygame.image.load("carro_eletrico.png").convert_alpha(), (70, 70)
    )
    carro_combustao_img = pygame.transform.scale(
        pygame.image.load("carro_combustao.png").convert_alpha(), (70, 70)
    )

    img_normal = pygame.transform.scale(
        pygame.image.load("pessoa_normal.png").convert_alpha(), (70, 70)
    )
    img_urgente = pygame.transform.scale(
        pygame.image.load("pessoa_urgente.png").convert_alpha(), (70, 70)
    )
    img_premium = pygame.transform.scale(
        pygame.image.load("pessoa_premium.png").convert_alpha(), (70, 70)
    )
    bomba_gasolina=pygame.transform.scale(
        pygame.image.load("bombaG.png").convert_alpha(), (70, 70)
    )
    bomba_eletrica=pygame.transform.scale(
        pygame.image.load("bombaE.png").convert_alpha(), (70, 70)
    )
    abastecimento=pygame.transform.scale(
        pygame.image.load("abastecer.png").convert_alpha(), (NODE_RADIUS*2,NODE_RADIUS*2)
    )

    tempo_multiplier = 1.0
    running = True
    barra_x=50
    barra_y = 950
    barra_largura = 300
    barra_altura = 20

    tempo_min = 0.5
    tempo_max = 5.0
    tempo_multiplier = 1.0

    barra_pos = (tempo_multiplier - tempo_min) / (tempo_max - tempo_min)
    arrastando = False
    algoritmo_selecionado = "A*"
    algoritmos = ["A*", "Dijkstra", "Greedy"]
    dropdown_aberto = False
    scroll_offset = 0


    while running:
        screen.fill(WHITE)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                indicador_x = barra_x + int(barra_pos * barra_largura)
                indicador_rect = pygame.Rect(indicador_x - 8, barra_y - 8, 16, barra_altura + 16)

                if indicador_rect.collidepoint(mx, my):
                    arrastando = True
                    
                # Clique no dropdown principal
                if dropdown_rect.collidepoint(mx, my):
                    dropdown_aberto = not dropdown_aberto

                # Clique nas opções
                elif dropdown_aberto:
                    for i, r in enumerate(opcao_rects):
                        if r.collidepoint(mx, my):
                            algoritmo_selecionado = algoritmos[i]
                            dropdown_aberto = False
                            print("Algoritmo selecionado:", algoritmo_selecionado)
                            break
                else:
                    dropdown_aberto = False


            elif event.type == pygame.MOUSEBUTTONUP:
                arrastando = False

            elif event.type == pygame.MOUSEMOTION and arrastando:
                mx, _ = event.pos
                mx = max(barra_x, min(barra_x + barra_largura, mx))
                barra_pos = (mx - barra_x) / barra_largura

                # quantização em passos de 0.1
                passos = round(barra_pos * ((tempo_max - tempo_min) / 0.1))
                tempo_multiplier = tempo_min + passos * 0.1
                barra_pos = (tempo_multiplier - tempo_min) / (tempo_max - tempo_min)
            
            elif event.type == pygame.MOUSEWHEEL:
                mx, my = pygame.mouse.get_pos()
                if mx >= SIM_WIDTH:
                    scroll_offset += event.y * SCROLL_SPEED



        acumulador = getattr(simular, "acumulador", 0.0)
        acumulador += tempo_multiplier

        while acumulador >= 1.0:
            estado.atualizaEstado(algoritmo_selecionado)   # 1 segundo lógico
            atualizar_estado_visual_pedidos(estado, tempo_logico)
            acumulador -= 1.0
            tempo_logico += 1  

        simular.acumulador = acumulador
     
        # Arestas
        for nodo in grafo.m_graph.keys():
            for edge in grafo.m_graph[nodo]:
                if edge.velocidade <= 20:
                    cor = RED
                elif edge.velocidade <= 40:
                    cor = (255, 165, 0)
                else:
                    cor = GREEN
                pygame.draw.line(screen, cor, pos[nodo], pos[edge.adjacente], 6)

        # Nodos
        for nodo, (x, y) in pos.items():
            if(nodo in estado.abastecimento.postos):
                screen.blit(bomba_eletrica, (x-110,y-5))
                screen.blit(bomba_gasolina,(x-60,y+10))
                rect = abastecimento.get_rect(center=(x, y))
                screen.blit(abastecimento, rect)
            else:
                pygame.draw.circle(screen, BLUE, (x, y), NODE_RADIUS)
            screen.blit(font.render(nodo, True, BLACK), (x -45, y - 10))
      
        # Carros
        for carro in estado.carrosOcupados:
            if carro.percurso:
                atualizar_visual_carro(carro, pos, grafo)
            img = carro_eletrico_img if carro.tipo == "Elétrico" else carro_combustao_img
            rect = img.get_rect(center=(int(carro.x), int(carro.y)))
            screen.blit(img, rect)

        
        imagens_pessoas = {
            "normal": img_normal,
            "urgente": img_urgente,
            "premium": img_premium
        }

        desenhar_pessoas(screen, estado, pos, imagens_pessoas)

        # Sidebar :
        pygame.draw.rect(screen, GRAY, (SIM_WIDTH, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT))
        
        dropdown_rect = pygame.Rect(SIM_WIDTH + 20, 20, SIDEBAR_WIDTH - 40, 30)

        opcao_rects = []
        for i, _ in enumerate(algoritmos):
            r = pygame.Rect(
                SIM_WIDTH + 20,
                20 + (i + 1) * 30,
                SIDEBAR_WIDTH - 40,
                30
            )
            opcao_rects.append(r)

        scroll_offset = min(0, scroll_offset)
        scroll_offset = max(-800, scroll_offset)    
        
        desenharStats(screen,estado,font)
        
        # Listagem de carros
        y_offset = 140 + scroll_offset
        line_height = 25

        for carro in estado.carrosOcupados + estado.carrosLivres:
            status = "Ocupado" if carro.percurso else "Livre"
            destino = carro.percurso[0] if carro.percurso else carro.nodoAtual

            percent = (carro.distanciaRestante / carro.distanciaMaxima) * 100

            if carro.tipo.lower() == "elétrico":
                energia = f"Bateria: {carro.distanciaRestante:.1f}/{carro.distanciaMaxima:.1f} km ({percent:.0f}%)"
            else:
                energia = f"Combustível: {carro.distanciaRestante:.1f}/{carro.distanciaMaxima:.1f} km ({percent:.0f}%) | Emissões de CO2: {carro.emissaoCOatual:.2f}"

            info1 = f"ID {carro.id} | {carro.tipo} | {status} | Próximo nó: {destino}"
            info2 = energia

            screen.blit(font.render(info1, True, BLACK), (SIM_WIDTH + 10, y_offset))
            y_offset += line_height

            screen.blit(font.render(info2, True, BLACK), (SIM_WIDTH + 20, y_offset))
            y_offset += line_height + 5


        # Dropdown principal
        pygame.draw.rect(screen, WHITE, dropdown_rect)
        pygame.draw.rect(screen, BLACK, dropdown_rect, 2)

        screen.blit(
            font.render(algoritmo_selecionado, True, BLACK),
            (dropdown_rect.x + 5, dropdown_rect.y + 5)
        )

        # Opções
        if dropdown_aberto:
            for i, r in enumerate(opcao_rects):
                pygame.draw.rect(screen, WHITE, r)
                pygame.draw.rect(screen, BLACK, r, 1)

                screen.blit(
                    font.render(algoritmos[i], True, BLACK),
                    (r.x + 5, r.y + 5)
                )

        # Barra do tempo:
        pygame.draw.rect(
                screen,
                (180, 180, 180),
                (barra_x, barra_y, barra_largura, barra_altura)
            )

        indicador_x = barra_x + int(barra_pos * barra_largura)
        pygame.draw.rect(
                screen,
                (50, 150, 50),
                (indicador_x - 6, barra_y - 6, 12, barra_altura + 12)
            )

        txt = font.render(f"Velocidade do tempo: {tempo_multiplier:.1f}x", True, BLACK)
        screen.blit(txt, (barra_x, barra_y - 25))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
