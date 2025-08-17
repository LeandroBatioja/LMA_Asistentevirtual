import tkinter as tk
from tkinter import filedialog
import os

def abrir_explorador_archivos():
    try:
        root = tk.Tk()
        root.withdraw()  # Oculta la ventana principal
        archivo = filedialog.askopenfilename(title="Selecciona un archivo para abrir")

        if archivo:
            os.startfile(archivo)  # Abre el archivo con la app predeterminada
            return f"He abierto el archivo: {os.path.basename(archivo)}"
        else:
            return "No seleccionaste ningún archivo."
    except Exception as e:
        return f"Ocurrió un error al intentar abrir el archivo: {e}"
