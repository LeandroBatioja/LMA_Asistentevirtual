import threading
import pygame
import win32api
import win32con
import win32gui
import time
import tkinter as tk
import os
from PIL import Image
_avatar_activo = False
_hilo_avatar = None

def run_avatar():
    global _avatar_activo
    _avatar_activo = True
    pygame.init()
    WIDTH, HEIGHT = 150, 150
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)
    pygame.display.set_caption("Avatar Animado")

    hwnd = pygame.display.get_wm_info()["window"]
    ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
    win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, ex_style | win32con.WS_EX_LAYERED)
    COLOR_KEY = (255, 0, 255)
    win32gui.SetLayeredWindowAttributes(hwnd, win32api.RGB(*COLOR_KEY), 0, win32con.LWA_COLORKEY)
    win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0, win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)

    base_path = os.path.dirname(os.path.abspath(__file__))  # <-- Aquí la corrección

    try:
        avatar_base = pygame.image.load(os.path.join(base_path, "avatar_base.png")).convert_alpha()
        mouth_closed = pygame.image.load(os.path.join(base_path, "mouth_closed.png")).convert_alpha()
        mouth_open = pygame.image.load(os.path.join(base_path, "mouth_open.png")).convert_alpha()
        eye_open = pygame.image.load(os.path.join(base_path, "eye_open.png")).convert_alpha()
        eye_closed = pygame.image.load(os.path.join(base_path, "eye_closed.png")).convert_alpha()
    except Exception as e:
        print(f"Error cargando imágenes del avatar: {e}")
        _avatar_activo = False
        pygame.quit()
        return

    scale_factor = WIDTH / 300
    avatar_base = pygame.transform.smoothscale(avatar_base, (int(avatar_base.get_width() * scale_factor), int(avatar_base.get_height() * scale_factor)))
    mouth_closed = pygame.transform.smoothscale(mouth_closed, (int(mouth_closed.get_width() * scale_factor), int(mouth_closed.get_height() * scale_factor)))
    mouth_open = pygame.transform.smoothscale(mouth_open, (int(mouth_open.get_width() * scale_factor), int(mouth_open.get_height() * scale_factor)))
    eye_open = pygame.transform.smoothscale(eye_open, (int(eye_open.get_width() * scale_factor), int(eye_open.get_height() * scale_factor)))
    eye_closed = pygame.transform.smoothscale(eye_closed, (int(eye_closed.get_width() * scale_factor), int(eye_closed.get_height() * scale_factor)))

    clock = pygame.time.Clock()
    start_time = time.time()
    dragging = False
    offset_x = 0
    offset_y = 0

    screen_width = win32api.GetSystemMetrics(0)
    screen_height = win32api.GetSystemMetrics(1)
    x = screen_width - WIDTH - 20
    y = 10

    while _avatar_activo:
        t = time.time() - start_time
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                _avatar_activo = False
                pygame.quit()
                return
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                offset_x, offset_y = mouse_x, mouse_y
                dragging = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False
            elif event.type == pygame.MOUSEMOTION and dragging:
                mouse_pos_global = win32api.GetCursorPos()
                x = mouse_pos_global[0] - offset_x
                y = mouse_pos_global[1] - offset_y
                x = max(0, min(screen_width - WIDTH, x))
                y = max(0, min(screen_height - HEIGHT, y))

        win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, x, y, WIDTH, HEIGHT, 0)
        screen.fill(COLOR_KEY)
        screen.blit(avatar_base, avatar_base.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

        eye_img = eye_closed if (t % 4) < 0.2 else eye_open
        mouth_img = mouth_open if (t % 0.8) < 0.4 else mouth_closed

        eye_left_pos = (int(WIDTH * 0.2), int(HEIGHT * 0.35))
        eye_right_pos = (int(WIDTH * 0.55), int(HEIGHT * 0.35))
        mouth_pos = (int(WIDTH * 0.3), int(HEIGHT * 0.7))

        screen.blit(eye_img, eye_left_pos)
        screen.blit(eye_img, eye_right_pos)
        screen.blit(mouth_img, mouth_pos)
        pygame.display.update()
        clock.tick(60)

    pygame.quit()

def iniciar_avatar():
    global _hilo_avatar, _avatar_activo
    if not _avatar_activo:
        _hilo_avatar = threading.Thread(target=run_avatar, daemon=True)
        _hilo_avatar.start()
        print("Avatar iniciado.")

def suspender_avatar():
    global _avatar_activo
    _avatar_activo = False
    print("Avatar detenido.")

def avatar_esta_activo():
    return _avatar_activo


# ---------- Interfaz simple para mostrar avatar o control ----------

def interfaz():
    root = tk.Tk()
    root.title("Control LMA")
    root.geometry("300x150")

    def toggle_avatar():
        global _avatar_activo
        if _avatar_activo:
            suspender_avatar()
            root.destroy()  # Cierra la interfaz cuando se apaga el avatar
        else:
            iniciar_avatar()
            boton_avatar.config(text="Detener Avatar")

    boton_avatar = tk.Button(root, text="Iniciar Avatar", command=toggle_avatar)
    boton_avatar.pack(pady=20)

    boton_salir = tk.Button(root, text="Salir", command=lambda: (suspender_avatar(), root.destroy()))
    boton_salir.pack(pady=20)

    def monitor_avatar():
        if not _avatar_activo:
            root.destroy()
        else:
            root.after(500, monitor_avatar)

    monitor_avatar()
    root.mainloop()


