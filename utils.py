import pygame
import os
from PIL import Image
from settings import WIDTH, HEIGHT, SPRITE_SCALING

def play_music(path, loops=-1):
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(0.02)
        pygame.mixer.music.play(loops)
    except: 
        pass

def load_animation_frames(path_pattern, count):
    frames = []
    for i in range(1, count + 1):
        full_path = path_pattern.replace("#", str(i))
        if os.path.exists(full_path):
            img = pygame.image.load(full_path).convert_alpha()
            frames.append(pygame.transform.scale(img, SPRITE_SCALING))
        else:
            # Caso o arquivo não exista, cria uma superfície vazia para não quebrar o jogo
            frames.append(pygame.Surface(SPRITE_SCALING, pygame.SRCALPHA))
    return frames

class AnimatedBackground:
    def __init__(self, gif_path):
        self.frames = []
        try:
            gif = Image.open(gif_path)
            for frame_index in range(gif.n_frames):
                gif.seek(frame_index)
                # Converte o frame do PIL para uma string e depois para uma superfície do Pygame
                frame_pygame = pygame.image.fromstring(gif.tobytes(), gif.size, gif.mode)
                frame_pygame = pygame.transform.scale(frame_pygame, (WIDTH, HEIGHT))
                self.frames.append(frame_pygame)
        except:
            # Fallback caso o GIF dê erro de carregamento
            err_surf = pygame.Surface((WIDTH, HEIGHT))
            err_surf.fill((100, 100, 100))
            self.frames.append(err_surf)
            
        self.current_frame = 0
        self.last_update = pygame.time.get_ticks()
        
        # CONTROLE DE VELOCIDADE:
        # Aumente este número para o GIF ficar mais lento (ex: 200)
        # Diminua para o GIF ficar mais rápido (ex: 50)
        self.frame_delay = 200

    def draw(self, surface):
        now = pygame.time.get_ticks()
        
        # Lógica de temporizador para trocar os frames
        if now - self.last_update > self.frame_delay:
            self.current_frame = (self.current_frame + 1) % len(self.frames)
            self.last_update = now
            
        surface.blit(self.frames[self.current_frame], (0, 0))