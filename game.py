import pgzrun
import random
import math
from pygame import Rect
import pygame
pygame.mixer.init()
print("Mixer inicializado:", pygame.mixer.get_init())

WIDTH = 800
HEIGHT = 600

# Estados do jogo
MENU = 0
JOGANDO = 1
PERDEU = 2

estado_atual = MENU
som_ligado = True

from pgzero import music

# Plataformas do cenário
plataformas = [
    Rect(0, 550, 800, 50),
    Rect(100, 450, 150, 20),
    Rect(350, 400, 200, 20),
    Rect(600, 350, 150, 20),
    Rect(200, 300, 120, 20),
    Rect(500, 250, 180, 20),
]

# Posições das moedas
pos_moedas = [
    (175, 420),
    (450, 370),
    (675, 320),
    (260, 270),
    (580, 220),
]

moedas_no_jogo = []
pontos = 0


class PersonagemAnimado:
    """Classe base pra qualquer coisa que se move e tem animação"""
    def __init__(self, pos_x, pos_y, lista_frames, vel_anim):
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.lista_frames = lista_frames
        self.frame_atual = 0
        self.vel_anim = vel_anim
        self.contador_anim = 0
        self.ator = Actor(lista_frames[0])
        self.ator.pos = (pos_x, pos_y)
        
    def atualizar_animacao(self):
        self.contador_anim += 1
        if self.contador_anim >= self.vel_anim:
            self.contador_anim = 0
            self.frame_atual = (self.frame_atual + 1) % len(self.lista_frames)
            self.ator.image = self.lista_frames[self.frame_atual]
    
    def atualizar_posicao(self):
        self.ator.pos = (self.pos_x, self.pos_y)


class Heroi(PersonagemAnimado):
    """O personagem principal que a gente controla"""
    def __init__(self, x, y):
        frames_parado = ['hero_idle_0', 'hero_idle_1']
        super().__init__(x, y, frames_parado, 15)
        self.frames_andando = ['hero_walk_0', 'hero_walk_1', 'hero_walk_2']
        self.vel_x = 0
        self.vel_y = 0
        self.ta_pulando = False
        self.ta_andando = False
        self.velocidade = 3
        self.forca_pulo = 12
        self.gravidade = 0.6
        self.olhando_direita = True
        
    def atualizar(self):
        # Aplica gravidade
        self.vel_y += self.gravidade
        
        # Move horizontal
        self.pos_x += self.vel_x
        
        # Move vertical
        self.pos_y += self.vel_y
        
        # Atualiza posição do ator
        self.ator.x = self.pos_x
        self.ator.y = self.pos_y
        
        # Checa colisão com plataformas
        no_chao = False
        for plat in plataformas:
            if self.ator.colliderect(plat) and self.vel_y > 0:
                self.pos_y = plat.top - self.ator.height / 2
                self.vel_y = 0
                self.ta_pulando = False
                no_chao = True
                
        # Não deixa sair da tela
        if self.pos_x < 16:
            self.pos_x = 16
        if self.pos_x > WIDTH - 16:
            self.pos_x = WIDTH - 16
            
        # Troca animação dependendo do estado
        if self.ta_andando:
            self.lista_frames = self.frames_andando
            self.vel_anim = 8
        else:
            self.lista_frames = ['hero_idle_0', 'hero_idle_1']
            self.vel_anim = 15
            
        self.atualizar_animacao()
        self.atualizar_posicao()
        
    def ir_esquerda(self):
        self.vel_x = -self.velocidade
        self.ta_andando = True
        self.olhando_direita = False
        
    def ir_direita(self):
        self.vel_x = self.velocidade
        self.ta_andando = True
        self.olhando_direita = True
        
    def parar(self):
        self.vel_x = 0
        self.ta_andando = False
        
    def pular(self):
        if not self.ta_pulando:
            self.vel_y = -self.forca_pulo
            self.ta_pulando = True
            if som_ligado:
                try:
                    sounds.jump.play()
                except:
                    pass


class Inimigo(PersonagemAnimado):
    """Inimigo voador que fica patrulhando"""
    def __init__(self, x, y, limite_esq, limite_dir):
        frames = ['enemy_fly_0', 'enemy_fly_1', 'enemy_fly_2']
        super().__init__(x, y, frames, 10)
        self.limite_esq = limite_esq
        self.limite_dir = limite_dir
        self.velocidade = 1.5
        self.direcao = 1
        self.angulo_flutuacao = 0
        self.vel_flutuacao = 0.05
        self.base_y = y
        
    def atualizar(self):
        # Movimento de patrulha
        self.pos_x += self.velocidade * self.direcao
        
        # Inverte direção nos limites
        if self.pos_x >= self.limite_dir:
            self.pos_x = self.limite_dir
            self.direcao = -1
        elif self.pos_x <= self.limite_esq:
            self.pos_x = self.limite_esq
            self.direcao = 1
            
        # Flutuação vertical (efeito de voar)
        self.angulo_flutuacao += self.vel_flutuacao
        deslocamento = math.sin(self.angulo_flutuacao) * 8
        self.pos_y = self.base_y + deslocamento
        
        self.atualizar_animacao()
        self.atualizar_posicao()


class Moeda:
    """Moeda coletável"""
    def __init__(self, x, y):
        self.ator = Actor('coin')
        self.ator.pos = (x, y)
        self.coletada = False
        self.rotacao = 0
        
    def atualizar(self):
        if not self.coletada:
            self.rotacao += 3
            if self.rotacao >= 360:
                self.rotacao = 0


# Cria objetos do jogo
personagem = Heroi(100, 400)
inimigos = [
    Inimigo(200, 380, 150, 300),
    Inimigo(450, 330, 380, 580),
    Inimigo(300, 230, 220, 400),
]

for pos in pos_moedas:
    moedas_no_jogo.append(Moeda(pos[0], pos[1]))


def reiniciar_jogo():
    global personagem, inimigos, moedas_no_jogo, pontos, estado_atual
    personagem = Heroi(100, 400)
    inimigos = [
        Inimigo(200, 380, 150, 300),
        Inimigo(450, 330, 380, 580),
        Inimigo(300, 230, 220, 400),
    ]
    moedas_no_jogo = []
    for pos in pos_moedas:
        moedas_no_jogo.append(Moeda(pos[0], pos[1]))
    pontos = 0
    estado_atual = JOGANDO


def draw():
    screen.clear()
    
    if estado_atual == MENU:
        desenhar_menu()
    elif estado_atual == JOGANDO:
        desenhar_jogo()
    elif estado_atual == PERDEU:
        desenhar_game_over()


def desenhar_menu():
    screen.fill((25, 15, 45))
    screen.draw.text("PÁSSARO AVENTUREIRO", center=(400, 150), fontsize=65, color=(255, 200, 80))
    screen.draw.text("Colete moedas e desvie dos inimigos!", center=(400, 250), fontsize=28, color=(180, 220, 255))
    
    # Botão iniciar
    btn_iniciar = Rect(300, 320, 200, 50)
    screen.draw.filled_rect(btn_iniciar, (50, 200, 50))
    screen.draw.text("JOGAR", center=(400, 345), fontsize=35, color="white")
    
    # Botão som
    btn_som = Rect(300, 390, 200, 50)
    cor_som = (50, 150, 50) if som_ligado else (150, 50, 50)
    screen.draw.filled_rect(btn_som, cor_som)
    texto_som = "SOM: LIGADO" if som_ligado else "SOM: DESLIGADO"
    screen.draw.text(texto_som, center=(400, 415), fontsize=30, color="white")
    
    # Botão sair
    btn_sair = Rect(300, 460, 200, 50)
    screen.draw.filled_rect(btn_sair, (200, 50, 50))
    screen.draw.text("SAIR", center=(400, 485), fontsize=35, color="white")


def desenhar_jogo():
    screen.fill((135, 206, 235))
    
    # Desenha plataformas
    for plat in plataformas:
        screen.draw.filled_rect(plat, (101, 67, 33))
        
    # Desenha moedas
    for moeda in moedas_no_jogo:
        if not moeda.coletada:
            moeda.ator.draw()
            
    # Desenha inimigos
    for inimigo in inimigos:
        inimigo.ator.draw()
        
    # Desenha herói
    personagem.ator.draw()
    
    # Mostra pontuação
    screen.draw.text(f"Pontos: {pontos}/{len(pos_moedas)}", topleft=(10, 10), fontsize=40, color="white")


def desenhar_game_over():
    screen.fill((80, 30, 30))
    screen.draw.text("PERDEU!", center=(400, 200), fontsize=80, color="red")
    screen.draw.text(f"Pontuação final: {pontos}/{len(pos_moedas)}", center=(400, 300), fontsize=50, color="white")
    screen.draw.text("Clique para voltar ao menu", center=(400, 400), fontsize=35, color="lightgray")


def update():
    global estado_atual, pontos
    
    if estado_atual == JOGANDO and som_ligado:
        if not pygame.mixer.music.get_busy():
            pygame.mixer.music.play(-1)
    
    if estado_atual == JOGANDO:
        # Atualiza herói
        personagem.atualizar()
        
        # Atualiza inimigos
        for inimigo in inimigos:
            inimigo.atualizar()
            
        # Atualiza moedas
        for moeda in moedas_no_jogo:
            moeda.atualizar()
            
        # Checa colisão com moedas
        for moeda in moedas_no_jogo:
            if not moeda.coletada and personagem.ator.colliderect(moeda.ator):
                moeda.coletada = True
                pontos += 1
                if som_ligado:
                    try:
                        sounds.coin.play()
                    except:
                        pass
                        
        # Checa colisão com inimigos
        for inimigo in inimigos:
            if personagem.ator.colliderect(inimigo.ator):
                estado_atual = PERDEU
                if som_ligado:
                    try:
                        sounds.hit.play()
                    except:
                        pass
                        
        # Checa se ganhou
        if pontos >= len(pos_moedas):
            estado_atual = PERDEU
            
        # Controles do teclado
        if keyboard.left:
            personagem.ir_esquerda()
        elif keyboard.right:
            personagem.ir_direita()
        else:
            personagem.parar()
            
        if keyboard.space or keyboard.up:
            personagem.pular()


def on_mouse_down(pos):
    global estado_atual, som_ligado
    
    if estado_atual == MENU:
        # Botão iniciar
        if Rect(300, 320, 200, 50).collidepoint(pos):
            reiniciar_jogo()
            if som_ligado:
                try:
                    pygame.mixer.music.load('music/bgmusic.wav')
                    pygame.mixer.music.set_volume(1.0)
                    pygame.mixer.music.play(-1)
                    print("Música iniciada no botão!")
                except Exception as e:
                    print(f"Erro: {e}")
                    
        # Botão som
        elif Rect(300, 390, 200, 50).collidepoint(pos):
            som_ligado = not som_ligado
            if not som_ligado:
                try:
                    pygame.mixer.music.stop()
                except:
                    pass
                    
        # Botão sair
        elif Rect(300, 460, 200, 50).collidepoint(pos):
            exit()
            
    elif estado_atual == PERDEU:
        estado_atual = MENU
        try:
            music.stop()
        except:
            pass


pgzrun.go()