import pygame
import os
import math
from settings import *

class Player:
    def __init__(self, x, y, idle_frames, walk_frames, jump_frames, attack_frames, punch_frames):
        # SPRITE_SCALING define o tamanho padrão forçado (ex: 120, 160) nas configurações
        self.rect = pygame.Rect(x, y, SPRITE_SCALING[0], SPRITE_SCALING[1])
        
        # Garante que as coordenadas iniciais ancoram o personagem no chão
        self.ground_y = y + SPRITE_SCALING[1]
        
        self.health = 100
        self.special_meter = 100 
        self.is_special = False  
        self.velocity_y = 0
        self.is_jumping = False
        self.is_defending = False
        self.is_punching = False 
        self.is_shooting = False
        self.facing_left = False
        
        self.animations = {
            "idle": idle_frames,
            "walk": walk_frames,
            "jump": jump_frames,
            "attack": attack_frames, # Pistola
            "punch": punch_frames     # Soco
        }
        self.current_state = "idle"
        self.attack_start_time = 0
        self.attack_duration = 350 
        self.punch_start_time = 0
        self.punch_duration = 500 

        try:
            # Imagem de defesa também escalonada
            self.image_defend = pygame.image.load("assets/characters/Caloteiro/defense_1.png").convert_alpha()
            self.image_defend = pygame.transform.scale(self.image_defend, SPRITE_SCALING)
        except:
            self.image_defend = pygame.Surface(SPRITE_SCALING, pygame.SRCALPHA)
            pygame.draw.circle(self.image_defend, (0, 255, 0, 150), (SPRITE_SCALING[0]//2, SPRITE_SCALING[1]//2), 40)

    def handle_input(self, events):
        keys = pygame.key.get_pressed()
        now = pygame.time.get_ticks()

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_g:
                    self.is_special = not self.is_special

        if self.is_punching:
            if now - self.punch_start_time > self.punch_duration:
                self.is_punching = False
            else: return

        if self.is_shooting:
            if now - self.attack_start_time > self.attack_duration:
                self.is_shooting = False
            else: return

        self.is_defending = keys[pygame.K_f]
        
        if keys[pygame.K_v] and not self.is_defending and not self.is_jumping:
            self.is_punching = True
            self.punch_start_time = now
            self.current_state = "punch"
            return

        moving = False
        if not self.is_defending:
            speed = 9 if self.is_special else 6
            if keys[pygame.K_a]:
                self.rect.x -= speed
                self.facing_left = True
                moving = True
            elif keys[pygame.K_d]:
                self.rect.x += speed
                self.facing_left = False
                moving = True

            if not self.is_jumping:
                if keys[pygame.K_w] or keys[pygame.K_UP]:
                    self.is_jumping = True
                    self.velocity_y = -15 
            else:
                if not keys[pygame.K_w] and not keys[pygame.K_UP] and self.velocity_y < -5:
                    self.velocity_y = -5

        if self.is_jumping:
            self.current_state = "jump"
        elif moving:
            self.current_state = "walk"
        else:
            self.current_state = "idle"

    def update(self):
        # Física de Pulo mantida
        if self.is_jumping:
            self.rect.y += self.velocity_y
            self.velocity_y += 0.8 
            if self.rect.top < 0:
                self.rect.top = 0
                self.velocity_y = 0
            if self.rect.bottom >= HEIGHT - 50: 
                self.rect.bottom = HEIGHT - 50
                self.is_jumping = False
                self.velocity_y = 0

        now = pygame.time.get_ticks()
        if self.is_shooting:
            self.current_state = "attack"
        elif self.is_punching:
            self.current_state = "punch"

    def get_punch_rect(self):
        # Hitbox baseada no tamanho padronizado
        range_punch = 70 if self.is_special else 50
        if self.facing_left:
            return pygame.Rect(self.rect.left - range_punch, self.rect.y, range_punch, self.rect.height)
        else:
            return pygame.Rect(self.rect.right, self.rect.y, range_punch, self.rect.height)

    def draw(self, screen):
        now = pygame.time.get_ticks()
        
        # Seleção do Sprite Padronizado
        if self.is_defending:
            sprite = self.image_defend
        else:
            anim_list = self.animations.get(self.current_state, self.animations["idle"])
            if self.current_state == "jump":
                if self.velocity_y < -5: idx = 0 
                elif -5 <= self.velocity_y <= 5: idx = 1 
                else: idx = 2 
                idx = min(idx, len(anim_list) - 1)
            elif self.current_state == "punch":
                elapsed = now - self.punch_start_time
                idx = min(elapsed // (self.punch_duration // 3), 2)
            elif self.current_state == "attack":
                elapsed = now - self.attack_start_time
                idx = min(elapsed // (self.attack_duration // 2), 1)
            elif self.current_state == "walk":
                idx = (now // ANIMATION_SPEED) % len(anim_list)
            else:
                idx = 0
            
            # Garante que pegamos um frame válido ou idle
            if not anim_list:
                 sprite = self.animations["idle"][0]
            else:
                 sprite = anim_list[idx]

        # Espelhamento (Inversão Horizontal)
        if self.facing_left:
            sprite = pygame.transform.flip(sprite, True, False)

        # Efeito de Especial (Brilho Azul) mantido
        if self.is_special:
            special_surface = sprite.copy()
            special_surface.fill((0, 50, 200), special_flags=pygame.BLEND_RGB_ADD)
            screen.blit(special_surface, self.rect)
        else:
            screen.blit(sprite, self.rect)

# Classe Enemy padronizada também (Caso use)
class Enemy:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, SPRITE_SCALING[0], SPRITE_SCALING[1])
        self.health = 100
        self.state = "entering"
    def update(self, player_rect):
        if self.state == "entering":
            self.rect.x -= 4
            if self.rect.x <= WIDTH - 300:
                self.state = "shooting"
    def draw(self, screen):
        # Exemplo de barra de vida sobre o inimigo
        pygame.draw.rect(screen, (255, 0, 0), (self.rect.x, self.rect.y - 20, self.rect.width * (self.health/100), 10))
        # Exemplo de corpo do inimigo (substituir por imagem padronizada)
        pygame.draw.rect(screen, (200, 0, 0), self.rect)