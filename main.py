import pygame
import sys
import os
import random 
import math
from settings import *
from utils import *
from ui import *
from entities import Player, Enemy

# --- INICIALIZAÇÃO ---
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Heróis da Shopee - Combate Tático")
clock = pygame.time.Clock()

# --- FONTES E ASSETS ---
try:
    font_title = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 20) 
    font_button = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 14) 
    font_phase = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 25)
    font_names = pygame.font.Font("assets/fonts/PressStart2P-Regular.ttf", 16)
except:
    font_title = pygame.font.SysFont("arial", 30, bold=True); font_button = pygame.font.SysFont("arial", 20, bold=True)
    font_phase = pygame.font.SysFont("arial", 35, bold=True); font_names = pygame.font.SysFont("arial", 18, bold=True)

animated_menu_bg = AnimatedBackground("assets/background/menu_principal.gif")
try:
    animated_fase1_bg1 = AnimatedBackground("assets/background/cenario-fase1.png")
    animated_fase1_bg2 = AnimatedBackground("assets/background/cenario2-fase1.png")
    splash_fase1 = pygame.image.load("assets/background/splash_fase1.png").convert()
    splash_fase1 = pygame.transform.scale(splash_fase1, (WIDTH, HEIGHT))
except:
    animated_fase1_bg1 = animated_fase1_bg2 = splash_fase1 = None

characters_data = [
    {"name": "Caloteiro", "image": pygame.image.load("assets/characters/Caloteiro/Caloteiro.jpeg")},
    {"name": "Homossexual", "image": pygame.image.load("assets/characters/Homossexual.jpeg")},
    {"name": "Pinóquio", "image": pygame.image.load("assets/characters/Pinoquio.jpeg")},
    {"name": "Autista", "image": pygame.image.load("assets/characters/Autista.jpeg")},
]
# Padroniza as imagens de seleção para não distorcer o menu
for char in characters_data: char["image"] = pygame.transform.scale(char["image"], (140, 200))

# --- CARREGAMENTO CALOTEIRO (ATUALIZADO COM PADRONIZAÇÃO) ---
base_path = "assets/characters/Caloteiro/"

# Criamos um dicionário vazio para as animações
caloteiro_anims = {}

# Lista de animações e a quantidade de frames que cada uma tem
anims_config = [
    ("idle", 1),
    ("walk", 2),
    ("jump", 3),
    ("attack", 2), # Pistola
    ("punch", 3)   # Soco
]

# Função auxiliar atualizada para forçar o escalonamento padronizado
def load_and_scale_frames(filepath_pattern, num_frames):
    frames = []
    for i in range(1, num_frames + 1):
        # Resolve o padrão de nome (ex: idle_#.png vira idle_1.png)
        filename = filepath_pattern.replace("#", str(i))
        try:
            # Carrega a imagem original
            img = pygame.image.load(filename).convert_alpha()
            # FORÇA o redimensionamento para SPRITE_SCALING definido nas configurações
            img = pygame.transform.scale(img, SPRITE_SCALING)
            frames.append(img)
        except:
            # Cria um sprite de erro se a imagem faltar, mas mantendo o tamanho padrão
            err_surf = pygame.Surface(SPRITE_SCALING, pygame.SRCALPHA)
            pygame.draw.rect(err_surf, (255, 0, 255), (0,0,SPRITE_SCALING[0],SPRITE_SCALING[1]))
            frames.append(err_surf)
            print(f"Erro ao carregar frame: {filename}")
    return frames

# Carrega todas as animações forçando o tamanho padrão
for anim_name, num_frames in anims_config:
    filepath_pattern = os.path.join(base_path, f"{anim_name}_#.png")
    caloteiro_anims[anim_name] = load_and_scale_frames(filepath_pattern, num_frames)

try:
    money_img = pygame.image.load("assets/objects/money.png").convert_alpha()
    money_img = pygame.transform.scale(money_img, (35, 25))
except:
    money_img = None

# --- ESTADOS DO JOGO (Mantidos) ---
game_state = "start_menu"; target_state = None; is_fading = False; fade_alpha = 0; fade_speed = 5
state_change_time = 0; intro_music_started = False; fase1_music_started = False
title_alpha, btn1_alpha, btn2_alpha, btn3_alpha = 0, 0, 0, 0; anim_speed = 4
fase_parte = 1; player = None; enemies = []; projectiles = []
total_enemies_killed = 0; max_enemies_fase = 5; last_shot_time = 0; last_punch_damage_time = 0

def start_transition(next_state):
    global target_state, is_fading; target_state = next_state; is_fading = True

def handle_transition():
    global fade_alpha, is_fading, game_state, target_state, state_change_time
    if not is_fading and fade_alpha == 0: return
    fade_surface = pygame.Surface((WIDTH, HEIGHT)); fade_surface.fill((0, 0, 0))
    if is_fading:
        fade_alpha += fade_speed
        if fade_alpha >= 255: fade_alpha = 255; game_state = target_state; is_fading = False; state_change_time = pygame.time.get_ticks()
    else:
        fade_alpha -= fade_speed
        if fade_alpha < 0: fade_alpha = 0
    fade_surface.set_alpha(fade_alpha); screen.blit(fade_surface, (0, 0))

def draw_ui(screen, player):
    draw_health_bar(screen, 20, 20, player.health)
    pygame.draw.rect(screen, BLACK, (20, 45, 204, 14))
    pygame.draw.rect(screen, (0, 0, 150), (22, 47, 200, 10))
    special_width = (player.special_meter / 100) * 200
    pygame.draw.rect(screen, (0, 191, 255), (22, 47, special_width, 10))

# --- LOOP PRINCIPAL (Mantido com Padronização) ---
running = True
while running:
    clock.tick(60)
    current_time = pygame.time.get_ticks()
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT: running = False

    if game_state == "start_menu":
        if not intro_music_started: play_music("assets/music/musica-menu.mp3"); intro_music_started = True
        animated_menu_bg.draw(screen)
        if title_alpha < 255: title_alpha += anim_speed
        elif btn1_alpha < 255: btn1_alpha += anim_speed
        elif btn2_alpha < 255: btn2_alpha += anim_speed
        elif btn3_alpha < 255: btn3_alpha += anim_speed
        draw_text_centered_alpha(screen, "HERÓIS DA SHOPEE CONTRA AS FORÇAS DO MAL", font_title, GOLD, BLACK, 100, title_alpha)
        if draw_button_alpha(screen, font_button, "NEW GAME", 280, btn1_alpha, is_fading): start_transition("selection")
        draw_button_alpha(screen, font_button, "CONTINUE", 340, btn2_alpha, is_fading)
        draw_button_alpha(screen, font_button, "OPTIONS", 400, btn3_alpha, is_fading)

    elif game_state == "selection":
        screen.fill(GRAY_DARK)
        can_click = (current_time - state_change_time) > 300
        if draw_generic_button(screen, "VOLTAR", 20, 20, 120, 35, font_button, is_fading): start_transition("start_menu")
        draw_text_centered_alpha(screen, "Selecione seu personagem", font_phase, WHITE, BLACK, 40, 255)
        positions = [(120,200),(340,200),(560,200),(780,200)]
        for i, char in enumerate(characters_data):
            x, y = positions[i]; rect = pygame.Rect(x, y, 140, 200)
            pygame.draw.rect(screen, WHITE, rect.inflate(12,12), border_radius=15); pygame.draw.rect(screen, BLACK, rect.inflate(8,8), border_radius=15)
            screen.blit(char["image"], (rect.x, rect.y))
            n_txt = font_names.render(char["name"], True, WHITE); screen.blit(n_txt, n_txt.get_rect(center=(rect.centerx, rect.bottom + 20)))
            if rect.collidepoint(pygame.mouse.get_pos()) and not is_fading and can_click:
                pygame.draw.rect(screen, (0,200,255), rect.inflate(12,12), 4, border_radius=15)
                if pygame.mouse.get_pressed()[0]:
                    # Inicializa o Player com as animações JÁ PADRONIZADAS
                    player = Player(80, HEIGHT-SPRITE_SCALING[1]-50, caloteiro_anims["idle"], caloteiro_anims["walk"], caloteiro_anims["jump"], caloteiro_anims["attack"], caloteiro_anims["punch"])
                    start_transition("transition"); transition_start_time = current_time; pygame.mixer.music.fadeout(2000)

    elif game_state == "transition":
        if splash_fase1: screen.blit(splash_fase1, (0, 0))
        else: screen.fill(BLACK)
        draw_text_centered_alpha(screen, "Fase 1 - Ilha Epstein", font_phase, WHITE, BLACK, HEIGHT//2 - 20, 255)
        if current_time - transition_start_time > 3000: game_state = "playing"

    elif game_state == "playing":
        if not fase1_music_started: play_music("assets/music/fase1.mp3"); fase1_music_started = True
        if fase_parte == 1 and animated_fase1_bg1: animated_fase1_bg1.draw(screen)
        elif fase_parte == 2 and animated_fase1_bg2: animated_fase1_bg2.draw(screen)
        else: screen.fill((50, 0, 50))
        
        player.handle_input(events)
        player.update()
        
        keys = pygame.key.get_pressed()
        if (keys[pygame.K_SPACE]) and current_time - last_shot_time > 600:
            if not player.is_defending and not player.is_punching:
                player.is_shooting = True; player.attack_start_time = current_time; last_shot_time = current_time

        if player.is_shooting:
            elapsed = current_time - player.attack_start_time
            if 170 < elapsed < 200: 
                shot_exists = any(p.get('spawn_time') == player.attack_start_time for p in projectiles)
                if not shot_exists:
                    proj_speed = -12 if player.facing_left else 12
                    if player.is_special: proj_speed *= 1.5
                    proj_x = player.rect.left if player.facing_left else player.rect.right
                    # Altura do tiro baseada no tamanho padronizado
                    projectiles.append({"rect": pygame.Rect(proj_x, player.rect.centery - (SPRITE_SCALING[1] * 0.15), 35, 25), "speed": proj_speed, "spawn_time": player.attack_start_time})

        if player.is_punching:
            elapsed_punch = current_time - player.punch_start_time
            if 330 < elapsed_punch < 480:
                punch_hitbox = player.get_punch_rect()
                for enemy in enemies:
                    if punch_hitbox.colliderect(enemy.rect):
                        if current_time - last_punch_damage_time > 500:
                            damage = 80 if player.is_special else 40
                            enemy.health -= damage; last_punch_damage_time = current_time

        for enemy in enemies[:]:
            enemy.update(player.rect); enemy.draw(screen)

        for proj in projectiles[:]:
            proj["rect"].x += proj["speed"]
            if money_img: screen.blit(money_img, proj["rect"])
            else: pygame.draw.rect(screen, (0, 255, 0), proj["rect"])
            if proj["rect"].x > WIDTH or proj["rect"].x < 0: projectiles.remove(proj)
            else:
                for enemy in enemies[:]:
                    if proj["rect"].colliderect(enemy.rect):
                        enemy.health -= 25; 
                        if proj in projectiles: projectiles.remove(proj)
                        if enemy.health <= 0: enemies.remove(enemy); total_enemies_killed += 1

        player.draw(screen)
        draw_ui(screen, player)

    handle_transition()
    pygame.display.flip()

pygame.quit()
sys.exit()