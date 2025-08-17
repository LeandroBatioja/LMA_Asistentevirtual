import pygame
from PIL import Image

pygame.init()

# Funciones de dibujo
def draw_avatar_base(surf):
    pygame.draw.circle(surf, (255, 224, 189), (100, 100), 90)  # piel
    pygame.draw.circle(surf, (200, 170, 130), (100, 100), 90, 4)  # borde

def draw_eye_open(surf, pos):
    pygame.draw.ellipse(surf, (255,255,255), (*pos, 80, 50))  # ojo blanco
    pygame.draw.circle(surf, (0,0,0), (pos[0] + 40, pos[1] + 25), 15)  # pupila

def draw_eye_closed(surf, pos):
    pygame.draw.line(surf, (0,0,0), (pos[0], pos[1] + 25), (pos[0] + 80, pos[1] + 25), 8)

def draw_mouth_open(surf, pos):
    pygame.draw.ellipse(surf, (200, 0, 0), (*pos, 80, 40))  # rojo
    pygame.draw.ellipse(surf, (0, 0, 0), (pos[0] + 15, pos[1] + 10, 50, 20))  # interior negro

def draw_mouth_closed(surf, pos):
    pygame.draw.line(surf, (0,0,0), (pos[0], pos[1] + 20), (pos[0] + 80, pos[1] + 20), 8)


# Generar los diferentes frames de la animación
def generate_animation_frames(size=(200, 200)):
    frames = []
    
    # Estados del avatar: [ojos_abiertos, boca_abierta]
    estados = [
        (True, False),
        (True, True),
        (False, True),
        (True, False),
        (False, False),
    ]
    
    for ojos_abiertos, boca_abierta in estados:
        surf = pygame.Surface(size, pygame.SRCALPHA)
        surf.fill((0, 0, 0, 0))
        
        draw_avatar_base(surf)
        
        # Ojos
        if ojos_abiertos:
            draw_eye_open(surf, (40, 60))  # ojo izquierdo
            draw_eye_open(surf, (80, 60))  # ojo derecho
        else:
            draw_eye_closed(surf, (40, 60))
            draw_eye_closed(surf, (80, 60))
        
        # Boca
        if boca_abierta:
            draw_mouth_open(surf, (60, 130))
        else:
            draw_mouth_closed(surf, (60, 130))
        
        # Convertir a formato que PIL pueda usar
        img_str = pygame.image.tostring(surf, "RGBA")
        img = Image.frombytes("RGBA", size, img_str)
        frames.append(img)

    return frames


# Crear y guardar el GIF
frames = generate_animation_frames()

frames[0].save("avatar.gif", save_all=True, append_images=frames[1:], duration=300, loop=0)
print("GIF animado guardado como avatar.gif")

pygame.quit()
