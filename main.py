# Carlos Andrée Mejía Tapia - Alexis Ponce Montaño 
# Programación Estructurada Grupo 432
# Proyecto Final: Match Match - Memorama de Multiplicaciones

import os, pickle, random
import sys
import pygame

pygame.init()

ANCHO, ALTO = 1280, 720
pygame.display.set_caption("Memorama de Multiplicaciones")
pantalla = pygame.display.set_mode((ANCHO, ALTO))
reloj = pygame.time.Clock()

# colores
GRAY = (128, 128, 128)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
DARKBLUE = (0, 0, 139)
SKYBLUE = (135, 206, 235)
LIGHTGRAY = (211, 211, 211)
DARKGRAY = (169, 169, 169)
RAYWHITE = (245, 245, 245)
BEIGE = (245, 245, 220)
JUGADORES_COLORES = [RED, BLUE, GREEN, YELLOW]

# pantallas
TITULO = 0
MENU = 1
INTERMISION = 2
UN_JUGADOR = 3
MULTIJUGADOR = 4
INSTRUCCIONES = 5
GAMEOVER = 6
GAMEOVER2 = 7

pantallaActual = TITULO
modoSeleccionado = None

# dividir los tamaños de letra por variables
font_titulo = pygame.font.SysFont("comicsansms", 40)
font_grande = pygame.font.SysFont("comicsansms", 60)
font_extragrande = pygame.font.SysFont("comicsansms", 100)
font_mediana = pygame.font.SysFont("comicsansms", 30)
font_pequena = pygame.font.SysFont("comicsansms", 22)

def textura(ruta, color_fallback):
    if os.path.exists(ruta):
        imagen_original = pygame.image.load(ruta).convert_alpha()
        return pygame.transform.scale(imagen_original, (ANCHO, ALTO))
    else:
        surf = pygame.Surface((ANCHO, ALTO))
        surf.fill(color_fallback)
        return surf

#################################################################################################### IMAGENES

fondoTitulo = textura("recursos/fondoTitulo.png", BLACK)
fondoMenu = textura("recursos/fondoMenu.png", BLACK)
fondoJuego = textura("recursos/fondojuego.png", BLACK)
fondoInstrucciones = textura("recursos/fondoInstrucciones.png", BLACK)
fondoGameOver = textura("recursos/fondoGameOver.png", BLACK)
fondoReady = textura("recursos/fondoReady.png", BLACK)

#################################################################################################### IMAGENES

if os.path.exists("recursos/iconoVentana.png"):
    pygame.display.set_icon(pygame.image.load("recursos/iconoVentana.png"))

filas = 5 # variables
columnas = 12
cartasTotales = 60
cards = []

carta1, carta2 = -1, -1 # variables globales
jugadorActual = 0
ganador = 0
pares = 0
timer_comprobar = 0.0

tiempoJuego = 180.0
tiempoTurno = 15.0
tiempoIntermision = 3.0

comprobarPar = False
continuar = False
mostrarTodasLasCartas = False

puntuaciones = [0, 0, 0, 0]
aciertos = 0
puntosTurno = 0
highScore = 0

# variables pantalla de Muerte Súbita
vivo = [False, False, False, False]
vivosRestantes = 0
MuerteSubita = False
MS_factorA = 0
MS_factorB = 0
MS_resultadoCorrecto = 0
jugadorRespondiendo = -1
revelarResultadoMS = False
tiempoResponderMS = 5.0
evaluarGanadorNormal = True

if os.path.exists("highscore.dat"): #archivo binario para High Score
    try:
        with open("highscore.dat", "rb") as f:
            highScore = pickle.load(f)
    except:
        highScore = 0

class Card: # constructor de clase
    def __init__(self): # inicializar objeto
        self.rect = pygame.Rect(0, 0, 80, 100)
        self.text = ""
        self.revelado = False
        self.emparejado = False
        self.resultado = False
        self.parID = 0
        self.colorParJugador = LIGHTGRAY

def crearCartas():
    global cards
    cards = [Card() for _ in range(cartasTotales)]
    resultadoUsado = [False] * 101
    index = 0
    par = 0

    while index < cartasTotales:
        while True:
            a = random.randint(1, 10)
            b = random.randint(1, 10)
            resultado = a * b
            if not resultadoUsado[resultado]:
                break
        
        resultadoUsado[resultado] = True

        # Carta Operación
        cards[index].text = f"{a} x {b}"
        cards[index].parID = par
        cards[index].resultado = False
        index += 1

        # Carta Resultado
        cards[index].text = f"{resultado}"
        cards[index].parID = par
        cards[index].resultado = True
        index += 1
        
        par += 1

def azarCartas():
    global cards
    random.shuffle(cards)

    anchoCarta, altoCarta = 80, 100
    espacioX, espacioY = 12, 12
    anchoTablero = (columnas * anchoCarta) + ((columnas - 1) * espacioX)
    inicioX = (ANCHO - anchoTablero) // 2
    inicioY = 90

    index = 0
    for fila in range(filas):
        for col in range(columnas):
            cards[index].rect.x = inicioX + col * (anchoCarta + espacioX)
            cards[index].rect.y = inicioY + fila * (altoCarta + espacioY)
            index += 1

def arcoiris(invertido = False):
    t = pygame.time.get_ticks() / 1000.0
    hue = (t * 100) % 360
    if invertido:
        hue = (360 - hue) % 360
    color = pygame.Color(0)
    color.hsva = (hue, 100, 100, 100)
    return color

def UpdateGame(dt, mouse_pos, click_detectado):
    global mostrarTodasLasCartas, carta1, carta2, comprobarPar, timer_comprobar
    global aciertos, puntosTurno, pares, pantallaActual, continuar, tiempoJuego, jugadorActual, tiempoTurno

    if click_detectado and not comprobarPar and not continuar:
        for i, card in enumerate(cards):
            if card.rect.collidepoint(mouse_pos):
                if not card.revelado and not card.emparejado:
                    card.revelado = True
                    if carta1 == -1:
                        carta1 = i
                    elif carta2 == -1:
                        carta2 = i
                        comprobarPar = True
                        timer_comprobar = 0.0

    if comprobarPar:
        timer_comprobar += dt
        if timer_comprobar >= 0.5:
            if cards[carta1].parID == cards[carta2].parID and cards[carta1].resultado != cards[carta2].resultado:
                cards[carta1].emparejado = True
                cards[carta2].emparejado = True
                aciertos += 1
                puntosTurno += 10
                pares += 1

                if pares >= 30:
                    if pantallaActual == MULTIJUGADOR:
                        puntuaciones[jugadorActual] += puntosTurno
                        puntosTurno = 0
                        pantallaActual = GAMEOVER2
                    else:
                        pantallaActual = GAMEOVER
                    return

                if pantallaActual == MULTIJUGADOR:
                    continuar = True

                cards[carta1].colorParJugador = JUGADORES_COLORES[jugadorActual]
                cards[carta2].colorParJugador = JUGADORES_COLORES[jugadorActual]
            else:
                # ocultar si fallan
                cards[carta1].revelado = False
                cards[carta2].revelado = False
                puntosTurno = 0
                tiempoJuego -= 5
                jugadorActual = (jugadorActual + 1) % 4
                tiempoTurno = 15.0

            carta1, carta2 = -1, -1
            comprobarPar = False

    if pantallaActual == UN_JUGADOR:
        continuar = False

def DrawGame(mouse_pos):
    for card in cards:
        if card.revelado or card.resultado or mostrarTodasLasCartas:
            if card.emparejado:
                pygame.draw.rect(pantalla, card.colorParJugador, card.rect)
            else:
                pygame.draw.rect(pantalla, RAYWHITE, card.rect)
            
            txt_surf = font_pequena.render(card.text, True, DARKBLUE)
            txt_rect = txt_surf.get_rect(center=card.rect.center)
            pantalla.blit(txt_surf, txt_rect)
        else:
            pygame.draw.rect(pantalla, SKYBLUE, card.rect)
            txt_surf = font_titulo.render("?", True, WHITE)
            txt_rect = txt_surf.get_rect(center=card.rect.center)
            pantalla.blit(txt_surf, txt_rect)

        if card.rect.collidepoint(mouse_pos) and not card.revelado and not card.emparejado:
            pygame.draw.rect(pantalla, YELLOW, card.rect, 4)
            # efecto amarrillo
            overlay = pygame.Surface((card.rect.width, card.rect.height), pygame.SRCALPHA)
            overlay.fill((255, 255, 0, int(255 * 0.20)))
            pantalla.blit(overlay, card.rect.topleft)
        else:
            pygame.draw.rect(pantalla, DARKBLUE, card.rect, 2)

#################################################################################################### MAIN
####################################################################################################

ejecutando = True
while ejecutando:
    dt = reloj.tick(60) / 1000.0  # Delta time
    posicionMouse = pygame.mouse.get_pos()
    click_detectado = False

    colorArcoiris = arcoiris()
    colorArcoirisInvertido = arcoiris(invertido=True)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False
            
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                click_detectado = True

        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_h:
                mostrarTodasLasCartas = not mostrarTodasLasCartas
            
            # oantallas
            if pantallaActual == MENU:
                if evento.key == pygame.K_1:
                    pantallaActual = INTERMISION
                    tiempoIntermision = 3.0
                    modoSeleccionado = UN_JUGADOR
                    tiempoJuego = 180.0
                    jugadorActual, pares, aciertos = 0, 0, 0
                    puntosTurno = 0
                    puntuaciones = [0, 0, 0, 0]
                    carta1, carta2 = -1, -1
                    crearCartas()
                    azarCartas()
                elif evento.key == pygame.K_2:
                    pantallaActual = INTERMISION
                    tiempoIntermision = 3.0
                    modoSeleccionado = MULTIJUGADOR
                    ganador, pares, jugadorActual = 0, 0, 0
                    puntosTurno = 0
                    puntuaciones = [0, 0, 0, 0]
                    carta1, carta2 = -1, -1
                    tiempoTurno = 15.0
                    puntuaciones = [0, 0, 0, 0]
                    MuerteSubita = False
                    jugadorRespondiendo = -1
                    revelarResultadoMS = False
                    evaluarGanadorNormal = True
                    crearCartas()
                    azarCartas()

                elif evento.key == pygame.K_3:
                    pantallaActual = INSTRUCCIONES
                elif evento.key == pygame.K_ESCAPE:
                    ejecutando = False
                elif evento.key == pygame.K_m:
                    pantallaActual = TITULO

            elif pantallaActual in [UN_JUGADOR, MULTIJUGADOR]:
                if evento.key == pygame.K_m:
                    pantallaActual = MENU
                if evento.key == pygame.K_p: # Debug boton P
                    pares = 29
                if evento.key == pygame.K_x: # Debug boton X
                    pantallaActual = GAMEOVER if pantallaActual == UN_JUGADOR else GAMEOVER2

                if pantallaActual == UN_JUGADOR and evento.key == pygame.K_s: # Debug boton S
                    tiempoJuego -= 50

                if continuar and pantallaActual == MULTIJUGADOR:
                    if evento.key == pygame.K_RETURN:
                        continuar = False
                        tiempoTurno = 10.0
                    elif evento.key == pygame.K_SPACE:
                        puntuaciones[jugadorActual] += puntosTurno
                        puntosTurno = 0
                        continuar = False
                        jugadorActual = (jugadorActual + 1) % 4
                        tiempoTurno = 15.0

            elif pantallaActual == INTERMISION:
                if evento.key == pygame.K_m:
                    pantallaActual = MENU

            elif pantallaActual == INSTRUCCIONES:
                if evento.key == pygame.K_m:
                    pantallaActual = MENU

            elif pantallaActual == GAMEOVER:
                if evento.key == pygame.K_m:
                    pantallaActual = MENU
                elif evento.key == pygame.K_r:
                    highScore = 0
                    try:
                        with open("highscore.dat", "wb") as f:
                            pickle.dump(highScore, f)
                    except: pass

            elif pantallaActual == GAMEOVER2:
                if not MuerteSubita:
                    if evento.key == pygame.K_m:
                        evaluarGanadorNormal = True
                        modoSeleccionado = MENU
                        pantallaActual = MENU
                else:
                    if jugadorRespondiendo == -1:
                        if evento.key == pygame.K_1 and vivo[0]: jugadorRespondiendo = 0
                        if evento.key == pygame.K_2 and vivo[1]: jugadorRespondiendo = 1
                        if evento.key == pygame.K_3 and vivo[2]: jugadorRespondiendo = 2
                        if evento.key == pygame.K_4 and vivo[3]: jugadorRespondiendo = 3
                    elif not revelarResultadoMS:
                        if evento.key == pygame.K_RETURN:
                            revelarResultadoMS = True
                            ganador = jugadorRespondiendo
                    else:
                        if evento.key == pygame.K_UP:
                            MuerteSubita = False
                        elif evento.key == pygame.K_DOWN:
                            vivo[jugadorRespondiendo] = False
                            vivosRestantes -= 1
                            if vivosRestantes <= 1:
                                for i in range(4):
                                    if vivo[i]:
                                        ganador = i
                                        break
                                MuerteSubita = False
                            else:
                                MS_factorA = random.randint(6, 9)
                                MS_factorB = random.randint(6, 9)
                                MS_resultadoCorrecto = MS_factorA * MS_factorB
                                jugadorRespondiendo = -1
                                revelarResultadoMS = False
                                tiempoResponderMS = 10.0

    if pantallaActual in [UN_JUGADOR, MULTIJUGADOR]:
        UpdateGame(dt, posicionMouse, click_detectado)

    if pantallaActual == TITULO:
        pantalla.blit(fondoTitulo, (0, 0))
        txt = font_titulo.render("MEMORAMA DE MULTIPLICACIONES", True, WHITE)
        pantalla.blit(txt, (250 , 120))

        botonJugar = pygame.Rect(550, 280, 200, 60)
        pygame.draw.rect(pantalla, DARKBLUE, botonJugar)
        pygame.draw.rect(pantalla, WHITE, botonJugar, 2)
        
        txt_jugar = font_mediana.render("JUGAR", True, colorArcoiris)
        pantalla.blit(txt_jugar, (txt_jugar.get_rect(center=botonJugar.center)))

        if botonJugar.collidepoint(posicionMouse):
            pygame.draw.rect(pantalla, YELLOW, botonJugar, 4)
            if click_detectado:
                pantallaActual = MENU

        txt_Nombre1 = font_pequena.render("Carlos Andree Mejia Tapia", True, BLACK)
        txt_Nombre2 = font_pequena.render("Alexis Ponce Montaño", True, BLACK)
        pantalla.blit(txt_Nombre1, (960, 635))
        pantalla.blit(txt_Nombre2, (960, 665))

    elif pantallaActual == MENU:
        pantalla.blit(fondoMenu, (0, 0))
        lbl1 = font_grande.render("SELECCIONA UN MODO:", True, WHITE)
        pantalla.blit(lbl1, (280, 15))
        
        pantalla.blit(font_pequena.render("1 - UN JUGADOR", True, WHITE), (530, 500))
        pantalla.blit(font_pequena.render("2 - MULTIJUGADOR", True, WHITE), (530, 540))
        pantalla.blit(font_pequena.render("3 - INSTRUCCIONES", True, WHITE), (530, 580))
        pantalla.blit(font_mediana.render("ESC - SALIR     M - PANTALLA DE TÍTULO", True, WHITE), (360, 650))

    elif pantallaActual == UN_JUGADOR:
        tiempoJuego -= dt 
        if tiempoJuego <= 0:
            tiempoJuego = 0
            pantallaActual = GAMEOVER

        pantalla.blit(fondoJuego, (0, 0))
        pygame.draw.rect(pantalla, BLACK, (558, 30, 180, 50))
        txt_tiempo = font_mediana.render(f"Tiempo: {int(tiempoJuego)}", True, RED)
        pantalla.blit(txt_tiempo, (565, 40))
        
        DrawGame(posicionMouse)
        
        pygame.draw.rect(pantalla, BLACK, (10, 650, 140, 40))
        pantalla.blit(font_pequena.render("M --> MENU", True, colorArcoiris), (20, 650))

    elif pantallaActual == MULTIJUGADOR:
        if not continuar:
            tiempoTurno -= dt # tiempo
        if tiempoTurno <= 0:
            if carta1 != -1: cards[carta1].revelado = False
            if carta2 != -1: cards[carta2].revelado = False
            carta1, carta2 = -1, -1
            puntosTurno = 0
            continuar = False
            jugadorActual = (jugadorActual + 1) % 4
            tiempoTurno = 15.0

        pantalla.blit(fondoJuego, (0, 0))
        pygame.draw.rect(pantalla, BLACK, (558, 30, 180, 50))
        
        txt_turn = font_mediana.render(f"Turno J{jugadorActual + 1}", True, JUGADORES_COLORES[jugadorActual])
        pantalla.blit(txt_turn, (565, 40))
        
        txt_time = font_mediana.render(f"Tiempo: {int(tiempoTurno)}", True, JUGADORES_COLORES[jugadorActual])
        pantalla.blit(txt_time, (850, 40))
        
        DrawGame(posicionMouse)

        if continuar:
            pygame.draw.rect(pantalla, BLACK, (225, 250, 850, 150))
            pantalla.blit(font_mediana.render("Pareja correcta!", True, GREEN), (470, 270))
            pantalla.blit(font_pequena.render("ENTER --> Turno extra", True, WHITE), (430, 330))
            pantalla.blit(font_pequena.render("ESPACIO --> Guardar puntos y continuar al sig. jugador", True, YELLOW), (300, 370))

        # tabla de puntuaciones
        for idx, col in enumerate(JUGADORES_COLORES):
            txt_p = font_mediana.render(f"J{idx+1}: {puntuaciones[idx]}", True, col)
            pantalla.blit(txt_p, (10, 20 + idx * 30))

        pygame.draw.rect(pantalla, BLACK, (10, 650, 140, 40))
        pantalla.blit(font_pequena.render("M --> MENU", True, colorArcoiris), (20, 650))

    elif pantallaActual == INTERMISION:
        tiempoIntermision -= dt
        pantalla.blit(fondoReady, (0, 0))
        if tiempoIntermision <= 0:
            pantallaActual = modoSeleccionado
        txt_num = font_grande.render(f"{max(0, int(tiempoIntermision + 1))}", True, WHITE)
        pantalla.blit(txt_num, (620, 410))

    elif pantallaActual == INSTRUCCIONES:
        pantalla.blit(fondoInstrucciones, (0, 0))
        pantalla.blit(font_pequena.render("M --> MENU", True, colorArcoiris), (20, 660))

    elif pantallaActual == GAMEOVER:
        pantalla.blit(fondoGameOver, (0, 0))
        if aciertos > highScore:
            highScore = aciertos
            try:
                with open("highscore.dat", "wb") as f:
                    pickle.dump(highScore, f)
            except: pass

        pantalla.blit(font_grande.render("Tiempo fuera!", True, colorArcoiris), (480, 15))
        pantalla.blit(font_grande.render("Pares revelados:", True, RED), (280, 300))
        pantalla.blit(font_extragrande.render(f"{aciertos}", True, colorArcoiris), (950, 250))
        pantalla.blit(font_grande.render(f"High Score: {highScore}", True, colorArcoirisInvertido), (825, 450))
        pantalla.blit(font_mediana.render("R ----> Borrar High Score", True, RED), (825, 550))
        pantalla.blit(font_mediana.render("Gracias por jugar.", True, colorArcoiris), (500, 600))
        pantalla.blit(font_mediana.render("M --> MENU", True, colorArcoiris), (500, 640))

    elif pantallaActual == GAMEOVER2:
        if evaluarGanadorNormal:
            maxPuntos = max(puntuaciones)
            vivosRestantes = 0
            for i in range(4):
                if puntuaciones[i] == maxPuntos:
                    vivo[i] = True
                    vivosRestantes += 1
                else:
                    vivo[i] = False

            if vivosRestantes > 1:
                MuerteSubita = True
                MS_factorA = random.randint(6, 9)
                MS_factorB = random.randint(6, 9)
                MS_resultadoCorrecto = MS_factorA * MS_factorB
                jugadorRespondiendo = -1
                revelarResultadoMS = False
                tiempoResponderMS = 5.0
            else:
                MuerteSubita = False
                ganador = puntuaciones.index(maxPuntos)
            evaluarGanadorNormal = False

        if MuerteSubita:
            if jugadorRespondiendo != -1 and not revelarResultadoMS:
                tiempoResponderMS -= dt
                if tiempoResponderMS <= 0.0:
                    vivo[jugadorRespondiendo] = False
                    vivosRestantes -= 1
                    if vivosRestantes <= 1:
                        ganador = vivo.index(True) if True in vivo else 0
                        MuerteSubita = False
                    else:
                        MS_factorA = random.randint(6, 9)
                        MS_factorB = random.randint(6, 9)
                        MS_resultadoCorrecto = MS_factorA * MS_factorB
                        jugadorRespondiendo = -1
                        tiempoResponderMS = 5.0

            pantalla.blit(fondoGameOver, (0, 0))
            pygame.draw.rect(pantalla, DARKGRAY, (250, 80, 800, 480))
            pantalla.blit(font_mediana.render("¡DESEMPATE DE MUERTE SÚBITA!", True, RED), (350, 110))
            pantalla.blit(font_pequena.render("Resuelvan la siguiente operación mentalmente:", True, WHITE), (320, 170))
            pantalla.blit(font_grande.render(f"{MS_factorA} x {MS_factorB} = ?", True, colorArcoiris), (520, 230))

            if jugadorRespondiendo == -1:
                pantalla.blit(font_pequena.render("¡El primero que sepa la respuesta presione su TECLA DE JUGADOR (1-4)!", True, YELLOW), (280, 340))
                textoEmpatados = "Solo pueden responder: " + "".join([f"J{i+1} " for i in range(4) if vivo[i]])
                pantalla.blit(font_pequena.render(textoEmpatados, True, LIGHTGRAY), (380, 390))
            else:
                pygame.draw.rect(pantalla, BLACK, (300, 330, 700, 200))
                pantalla.blit(font_pequena.render(f"JUGADOR {jugadorRespondiendo + 1} RESPONDE", True, JUGADORES_COLORES[jugadorRespondiendo]), (480, 350))
                
                if not revelarResultadoMS:
                    pantalla.blit(font_pequena.render("Dila en voz alta y presiona ENTER para verificar", True, WHITE), (360, 390))
                    pantalla.blit(font_pequena.render(f"TIEMPO RESTANTE: {tiempoResponderMS:.1f} seg", True, RED), (450, 440))
                else:
                    pantalla.blit(font_mediana.render(f"Resultado Real: {MS_resultadoCorrecto}", True, GREEN), (480, 400))
                    pantalla.blit(font_pequena.render("¿Contestó Correctamente?", True, WHITE), (480, 450))
                    pantalla.blit(font_pequena.render("[FLECHA ARRIBA] = SÍ (Gana)  |  [FLECHA ABAJO] = NO (Eliminado)", True, colorArcoirisInvertido), (290, 490))
        else:
            pantalla.blit(fondoGameOver, (0, 0))
            pantalla.blit(font_grande.render("Tabla de puntuación:", True, colorArcoiris), (370, 15))
            for i in range(4):
                pantalla.blit(font_mediana.render(f"Jugador {i+1}: {puntuaciones[i]}", True, JUGADORES_COLORES[i]), (280, 300 + i * 50))
            
            pantalla.blit(font_extragrande.render(f"J{ganador + 1}", True, colorArcoiris), (900, 250))
            pantalla.blit(font_grande.render("¡Ganaste!", True, colorArcoirisInvertido), (825, 450))
            pantalla.blit(font_mediana.render("Gracias por jugar.", True, colorArcoiris), (500, 600))
            pantalla.blit(font_mediana.render("M --> MENU", True, colorArcoiris), (500, 640))

    pygame.display.flip()

pygame.quit()
sys.exit()