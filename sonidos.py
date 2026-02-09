import pygame
import os

pygame.mixer.init()

DIRECTORIO_BASE = os.path.dirname(__file__)

def obtener_ruta(nombre_archivo):
    return os.path.join(DIRECTORIO_BASE, "sonidos", nombre_archivo)


def intro():
    ruta = obtener_ruta("intro.mp3")
    try:
        pygame.mixer.music.load(ruta)
        pygame.mixer.music.play(-1)
    except Exception as e:
        print(f"Error cargando música: {e}")

def detener_musica():
    pygame.mixer.music.stop()

def click():
    try:
        ruta = obtener_ruta("sonido_click.wav")
        pygame.mixer.Sound(ruta).play()
    except:
        pass

def venta():
    try:
        ruta = obtener_ruta("venta.wav")
        pygame.mixer.Sound(ruta).play()
    except:
        pass

def cancelar():
    try:
        ruta = obtener_ruta("cancelacion.wav")
        pygame.mixer.Sound(ruta).play()
    except:
        pass

def error():
    try:
        ruta = obtener_ruta("error.wav")
        pygame.mixer.Sound(ruta).play()
    except:
        pass