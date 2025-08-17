import pyttsx3
import speech_recognition as sr
import datetime
import os
import webbrowser



import time
import threading
import tkinter as tk

import subprocess
import re
import dateparser
from avatar.avatar import iniciar_avatar, suspender_avatar, interfaz



# --- FUNCIONES DE CONTROL DEL SISTEMA ---




from db_conexion import obtener_conexion

# Inicializamos modo en None para cargarlo desde BD al iniciar
modo = "activo"

def obtener_modo_actual():
    try:
        conexion = obtener_conexion()
        if conexion:
            cursor = conexion.cursor()
            cursor.execute("SELECT modo FROM estado_modo ORDER BY actualizado_en DESC LIMIT 1;")
            resultado = cursor.fetchone()
            conexion.close()
            modo_actual = resultado[0] if resultado else "activo"  # valor por defecto
            print(f"[DEBUG] obtener_modo_actual() -> {modo_actual}")
            return modo_actual
        else:
            print("[ERROR] No se pudo conectar para obtener modo")
            return "activo"
    except Exception as e:
        print(f"[ERROR] obtener_modo_actual: {e}")
        return "activo"

def set_modo(nuevo_modo):
    global modo
    print(f"[DEBUG] Cambio de modo: {modo} -> {nuevo_modo}")
    modo = nuevo_modo
    try:
        conexion = obtener_conexion()
        if conexion:
            cursor = conexion.cursor()
            cursor.execute("SELECT id FROM estado_modo LIMIT 1;")
            existe = cursor.fetchone()
            if existe:
                cursor.execute("UPDATE estado_modo SET modo=%s WHERE id=%s;", (nuevo_modo, existe[0]))
            else:
                cursor.execute("INSERT INTO estado_modo (modo) VALUES (%s);", (nuevo_modo,))
            conexion.commit()
            conexion.close()
            print("[DEBUG] Modo guardado en BD.")
        else:
            print("[ERROR] No se pudo conectar para guardar modo")
    except Exception as e:
        print(f"[ERROR] set_modo: {e}")

def consultar_modo_actual():
    modo_actual = obtener_modo_actual()
    print(f"[DEBUG] consultar_modo_actual() -> {modo_actual}")
    hablar(f"Actualmente estoy en modo: {modo_actual}")
    return modo_actual

# Al iniciar el programa, sincroniza modo global con la BD
modo = obtener_modo_actual()




# Variables de control

escuchar_activo = True
tarea_en_proceso = {"descripcion": None}
correo_en_proceso = {"para": None, "asunto": None, "contenido": None}


# Inicializar motor de voz
engine = pyttsx3.init()

# Listar voces disponibles
voices = engine.getProperty('voices')

for i, voice in enumerate(voices):
    print(f"{i}: {voice.name} - {voice.id} - {voice.languages}")

# Elegir una voz masculina estilo Jarvis
engine.setProperty('voice', voices[0].id)  # Cambia el índice si encuentras una voz mejor

engine.setProperty('rate', 150)  # Velocidad más pausada, estilo IA elegante
engine.setProperty('volume', 1.0)  # Máximo volumen

tareas = []
agendados = []
archivo_comandos = "comandos_personalizados.txt"
archivo_agenda = "agenda.txt"

comandos_web = {
    "facebook": "https://www.facebook.com",
    "instagram": "https://www.instagram.com",
    "youtube": "https://www.youtube.com",
    "tiktok": "https://www.tiktok.com",
    "google": "https://www.google.com",
    "whatsapp": "https://web.whatsapp.com",
    "netflix": "https://www.netflix.com",
    "gmail": "https://mail.google.com",
    "drive": "https://drive.google.com",
    "google maps": "https://maps.google.com",
    "reddit": "https://www.reddit.com",
    "x": "https://twitter.com",  # antes Twitter
    "linkedin": "https://www.linkedin.com",
    "chatgpt": "https://chat.openai.com",
    "github": "https://github.com",
    "stack overflow": "https://stackoverflow.com",
    "amazon": "https://www.amazon.com",
    "mercado libre": "https://www.mercadolibre.com",
    "spotify": "https://open.spotify.com",
    "deezer": "https://www.deezer.com",
    "bing": "https://www.bing.com",
    "yahoo": "https://www.yahoo.com",
    "outlook": "https://outlook.live.com",
    "notion": "https://www.notion.so",
    "canva": "https://www.canva.com"
}

comandos_programas = {
    "word": "start winword",
    "excel": "start excel",
    "powerpoint": "start powerpnt",
    "outlook": "start outlook",
    "bloc de notas": "notepad",
    "calculadora": "calc",
    "panel de control": "control",
    "explorador de archivos": "explorer",
    "configuración": "start ms-settings:",
    "administrador de tareas": "taskmgr",
    "símbolo del sistema": "cmd",
    "powershell": "powershell",
    "steam": "start steam",
    "epic games": "start com.epicgames.launcher://",
    "battle net": "start battlenet",
    "unity": "start unityhub",
    "visual studio": "start devenv",
    "vs code": "code",
    "paint": "mspaint",
    "wordpad": "write",
    "navegador": "start chrome",  # Cambia "chrome" por "msedge", "firefox" según el navegador predeterminado
    "spotify": "start spotify",
    "discord": "start discord",
    "zoom": "start zoom",
    "obs": "start obs64",
    "notion": "start notion",
    "whatsapp": "start whatsapp"
}






# Función para hablar con voz sintetizada
def hablar(texto):
    print(f"LMA: {texto}")
    engine.say(texto)
    engine.runAndWait()
def escuchar():
    from modo_abrir_archivo import abrir_explorador_archivos


    # aprendizaje y respuestas 
    from modo_aprendizaje import procesar_aprendizaje
    from modo_preguntas import obtener_respuesta
    global modo, escuchar_activo, tarea_en_proceso, correo_en_proceso

    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    print("🎤 Calibrando micrófono... (espera 1 segundo)")
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
        recognizer.energy_threshold = 300

    print("✅ Micrófono calibrado. Sistema en espera...")

    while escuchar_activo:
        try:
            with mic as source:
                print("🎧 Escuchando...")
                audio = recognizer.listen(source)

            comando = recognizer.recognize_google(audio, language="es-ES").lower().strip()
            print(f"🔊 Has dicho: {comando}")


            if "en qué modo estás" in comando or "modo actual" in comando:
                    consultar_modo_actual()
                    continue


            # MODO AGREGAR TAREA
            if obtener_modo_actual() == "agregar_tarea":
                if "salir de la tarea" in comando or "no agregar tarea" in comando:
                    hablar("Saliendo del modo agregar tarea.")
                    set_modo("activo")
                    tarea_en_proceso = {"descripcion": None}
                    iniciar_avatar()
                else:
                    procesar_tarea(comando)
                continue  

            # MODO PREGUNTAS
            if obtener_modo_actual() == "preguntas":
                if "salir de preguntas" in comando or "terminar preguntas" in comando:
                    hablar("Saliendo del modo preguntas.")
                    set_modo("activo")
                    iniciar_avatar()
                else:
                    hablar("Procesando su pregunta, un momento.")
                    try:
                        respuesta = obtener_respuesta(comando)
                        hablar(respuesta)
                    except:
                        hablar("No logré entender o responder su pregunta, inténtelo de nuevo.")
                continue  


            # MODO APRENDIZAJE
            if obtener_modo_actual() == "aprendizaje":
                if "salir de aprendizaje" in comando or "terminar aprendizaje" in comando:
                     hablar("Saliendo del modo aprendizaje.")
                     set_modo("activo")
                     iniciar_avatar()
                else:
                     procesar_aprendizaje(comando)
                     hablar("¿Quieres que siga aprendiendo? Dime lo que deseas que aprenda o di salir de aprendizaje.")
                continue 
            # Modo abrir archivo 
            if obtener_modo_actual() == "abrir_archivo":
                if "salir del explorador" in comando:
                    hablar("Saliendo del modo explorador de archivos.")
                    set_modo("activo")
                    iniciar_avatar()
             
                else:
                     hablar("Abriendo el explorador de archivos. Selecciona el archivo que deseas abrir.")
                     respuesta = abrir_explorador_archivos()
                     hablar(respuesta)
                continue



            # 🟢 Modo agregar correo
            if obtener_modo_actual() == "agregar_correo":
                if "salir del correo" in comando or "no mandar más correo" in comando:
                    hablar("Saliendo del modo enviar correo.")
                    set_modo("activo")
                    correo_en_proceso = {"para": None, "asunto": None, "contenido": None}
                    iniciar_avatar()
                    continue

                if correo_en_proceso["para"] is None:
                    hablar("¿A quién quieres enviar el correo?")
                    while correo_en_proceso["para"] is None:
                        with mic as source:
                            audio = recognizer.listen(source)
                        try:
                            respuesta = recognizer.recognize_google(audio, language="es-ES").lower().strip()
                            if "salir del correo" in respuesta or "no mandar más correo" in respuesta:
                                hablar("Saliendo del modo enviar correo.")
                                set_modo("activo")
                                correo_en_proceso = {"para": None, "asunto": None, "contenido": None}
                                iniciar_avatar()
                                break
                            correo_en_proceso["para"] = respuesta
                            print(f"📨 Destinatario: {correo_en_proceso['para']}")
                        except:
                            hablar("No te entendí, repite ¿A quién quieres enviar el correo?")
                    continue

                if correo_en_proceso["asunto"] is None:
                    hablar("¿Cuál es el asunto del correo?")
                    while correo_en_proceso["asunto"] is None:
                        with mic as source:
                            audio = recognizer.listen(source)
                        try:
                            respuesta = recognizer.recognize_google(audio, language="es-ES").lower().strip()
                            if "salir del correo" in respuesta or "no mandar más correo" in respuesta:
                                hablar("Saliendo del modo enviar correo.")
                                set_modo("activo")
                                correo_en_proceso = {"para": None, "asunto": None, "contenido": None}
                                iniciar_avatar()
                                break
                            correo_en_proceso["asunto"] = respuesta
                            print(f"📝 Asunto: {correo_en_proceso['asunto']}")
                        except:
                            hablar("No te entendí, repite ¿Cuál es el asunto?")
                    continue

                if correo_en_proceso["contenido"] is None:
                    hablar("¿Qué quieres decir en el contenido del correo?")
                    while correo_en_proceso["contenido"] is None:
                        with mic as source:
                            audio = recognizer.listen(source)
                        try:
                            respuesta = recognizer.recognize_google(audio, language="es-ES").lower().strip()
                            if "salir del correo" in respuesta or "no mandar más correo" in respuesta:
                                hablar("Saliendo del modo enviar correo.")
                                set_modo("activo")
                                correo_en_proceso = {"para": None, "asunto": None, "contenido": None}
                                iniciar_avatar()
                                break
                            correo_en_proceso["contenido"] = respuesta
                            print(f"📄 Contenido: {correo_en_proceso['contenido']}")
                        except:
                            hablar("No te entendí, repite ¿Cuál es el contenido?")
                    continue

                if all(correo_en_proceso.values()):
                    hablar(f"Resumen del correo: Para {correo_en_proceso['para']}, Asunto: {correo_en_proceso['asunto']}, Contenido: {correo_en_proceso['contenido']}. ¿Quieres que lo envíe?")
                    confirmado = False
                    while not confirmado:
                        with mic as source:
                            audio = recognizer.listen(source)
                        try:
                            respuesta = recognizer.recognize_google(audio, language="es-ES").lower().strip()
                            if "sí" in respuesta or "envía" in respuesta:
                                print("DEBUG - Datos para enviar correo:", correo_en_proceso)
                                ejecutar_comando("enviar correo", correo_en_proceso)
                                confirmado = True
                            elif "no" in respuesta or "cancelar" in respuesta:
                                hablar("Correo cancelado, no se envía.")
                                confirmado = True
                            elif "salir del correo" in respuesta or "no mandar más correo" in respuesta:
                                hablar("Saliendo del modo enviar correo.")
                                set_modo("activo")
                                correo_en_proceso = {"para": None, "asunto": None, "contenido": None}
                                iniciar_avatar()
                                break
                            else:
                                hablar("No te entendí, ¿Quieres que lo envíe? Responde sí o no.")
                        except:
                            hablar("No te entendí, repite por favor ¿Quieres que lo envíe?")

                    set_modo("activo")
                    correo_en_proceso = {"para": None, "asunto": None, "contenido": None}
                    iniciar_avatar()
                continue

            # 🔵 Modo normal
            if comando in ["salir", "termina", "cerrar"]:
                hablar("Saliendo. Hasta luego, que la pase bien.")
                suspender_avatar()
                escuchar_activo = False
                break

            if modo == "activo":
                if comando in ["apágate", "apagate", "apagarte"]:
                    hablar("Entrando en modo suspensión. Me mantendré a la escucha.")
                    set_modo("suspension")
                    suspender_avatar()

                elif "agregar tarea" in comando:
                    hablar("Entrando en modo Agregar Tarea, dime cuál es la tarea.")
                    set_modo("agregar_tarea")
                    tarea_en_proceso = {"descripcion": None}

                elif "modo agregar correo" in comando or "enviar correo" in comando:
                    hablar("Entrando en modo Agregar Correo. Solo se procesarán comandos para enviar correo o salir.")
                    set_modo("agregar_correo")
                    correo_en_proceso = {"para": None, "asunto": None, "contenido": None}

                elif "modo preguntas" in comando or "modo pregunta" in comando:
                    hablar("Entrando en modo Preguntas. Puedes preguntarme lo que quieras, o decir salir de preguntas.")
                    set_modo("preguntas")

                elif "modo aprendizaje" in comando or "modo aprender" in comando:
                    hablar("Entrando en modo Aprendizaje. Dime lo que quieres que aprenda, o di salir de aprendizaje.")
                    set_modo("aprendizaje")
                    continue
                    

                elif "abrir archivo" in comando or "modo abrir archivo" in comando:
                    hablar("Abriendo el explorador de archivos. Selecciona el archivo que deseas abrir.")
                    respuesta = abrir_explorador_archivos()
                    hablar(respuesta)
                  

                else:
                    print(f"⚙️ Procesando comando en modo ACTIVO: {comando}")
                    ejecutar_comando(comando)

            elif modo == "suspension":
                if any(trigger in comando for trigger in ["lma", "noelia", "leandro", "nayeli"]):
                    hablar("Modo activo reanudado. Aquí estoy de nuevo. ¿En qué puedo ayudarlo, jefe?")
                    set_modo("activo")
                    iniciar_avatar()
                else:
                    print("🛑 En modo suspensión. Ignorando comandos no válidos.")

        except sr.UnknownValueError:
            print("🤷 No entendí, repite por favor...")
        except sr.RequestError as e:
            print(f"⚠️ Error al conectar con el servicio de reconocimiento: {e}")
        except Exception as ex:
            print(f"🚨 Error inesperado: {ex}")






def interpretar_fecha_hora(texto):
    fecha = dateparser.parse(texto, languages=['es'])
    if fecha:
        return fecha.strftime("%Y-%m-%d %H:%M")  # lo conviertes a string para guardar
    return None

# Funciones para comandos personalizados y agenda
def guardar_comando_personalizado(frase, accion):
    with open(archivo_comandos, "a", encoding="utf-8") as f:
        f.write(f"{frase}|{accion}\n")


def cargar_comandos_personalizados():
    comandos = {}
    if os.path.exists(archivo_comandos):
        with open(archivo_comandos, "r", encoding="utf-8") as f:
            for linea in f:
                partes = linea.strip().split("|")
                if len(partes) == 2:
                    comandos[partes[0].lower()] = partes[1]
    return comandos









# Agregar tareas a la agenda
def agregar_tarea(desc, fecha_hora):
    with open(archivo_agenda, "a", encoding="utf-8") as f:
        f.write(f"{fecha_hora}|{desc}\n")
    print(f"📝 Tarea guardada: {desc} para {fecha_hora}")


def procesar_tarea(comando):
    global tarea_en_proceso, modo

    comando = comando.lower()

    if "no quiero agregar la tarea" in comando or "salir de la tarea" in comando:
        hablar("Tarea cancelada. Volviendo al modo activo.")
        tarea_en_proceso = {"descripcion": None}
        modo = "activo"
        iniciar_avatar()
        return

    if not tarea_en_proceso["descripcion"]:
        tarea_en_proceso["descripcion"] = comando
        hablar("Tarea registrada. ¿Para qué fecha y hora?")
    else:
        fecha_hora = interpretar_fecha_hora(comando)
        if fecha_hora:
            agregar_tarea(tarea_en_proceso["descripcion"], fecha_hora)
            tarea_en_proceso = {"descripcion": None}
            modo = "activo"
            hablar("Tarea agregada correctamente. Volviendo al modo activo.")
            iniciar_avatar()
        else:
            hablar("No entendí la fecha y hora. Intenta nuevamente.")


# Leer todas las tareas

def mostrar_tareas_interfaz_seguro():
    tareas_local = []
    agendados_local = []

    if not os.path.exists(archivo_agenda):
        hablar("No tienes tareas pendientes.")
        return

    with open(archivo_agenda, "r", encoding="utf-8") as f:
        contenido = f.readlines()

    if not contenido:
        hablar("No tienes tareas pendientes.")
        return

    ventana = tk.Tk()
    ventana.title("Tareas Pendientes")
    ventana.geometry("500x400")
    ventana.configure(bg="#D0EFFF")

    lista = tk.Listbox(ventana, font=("Arial", 12), width=60, height=15)
    lista.pack(pady=20)

    lineas_invalidas = 0
    for linea in contenido:
        partes = linea.strip().split("|", 1)
        if len(partes) == 2:
            fecha_hora, descripcion = partes
            item = f"{fecha_hora} - {descripcion}"
            lista.insert(tk.END, item)
            tareas_local.append(descripcion)
            agendados_local.append(fecha_hora)
        else:
            lineas_invalidas += 1

    if lineas_invalidas > 0:
        print(f"Advertencia: {lineas_invalidas} línea(s) mal formateadas en el archivo {archivo_agenda}.")

    if lista.size() == 0:
        hablar("No tienes tareas pendientes.")
        ventana.destroy()
        return

    boton_cerrar = tk.Button(ventana, text="Cerrar", command=ventana.destroy, bg="#FF9999", font=("Arial", 12))
    boton_cerrar.pack(pady=10)

    ventana.mainloop()






# Revisar tareas y avisar si falta un día o 4 horas
def revisar_tareas():
    while True:
        if os.path.exists(archivo_agenda):
            with open(archivo_agenda, "r", encoding="utf-8") as f:
                tareas = f.readlines()
            ahora = datetime.datetime.now()
            for tarea in tareas:
                fecha_texto, desc = tarea.strip().split("|")
                fecha = datetime.datetime.strptime(fecha_texto, "%Y-%m-%d %H:%M")
                diferencia = fecha - ahora
                if 0 < diferencia.total_seconds() <= 3600 * 4:
                    hablar(f"Atención, en menos de 4 horas tienes: {desc}")
                elif 3600 * 20 < diferencia.total_seconds() <= 3600 * 24:
                    hablar(f"Recuerda, mañana tienes: {desc}")
        time.sleep(3600)  # Revisa cada hora


       



dias_semana = {
    "lunes": 0,
    "martes": 1,
    "miércoles": 2,
    "miercoles": 2,
    "jueves": 3,
    "viernes": 4,
    "sábado": 5,
    "sabado": 5,
    "domingo": 6
}

def interpretar_fecha_hora(texto):
    ahora = datetime.datetime.now()
    texto = texto.lower()

    # Buscar el día de la semana
    for dia, numero in dias_semana.items():
        if dia in texto:
            # Calcular cuántos días faltan
            hoy = ahora.weekday()
            diferencia = (numero - hoy + 7) % 7
            if diferencia == 0:
                diferencia = 7  # Siempre el "que viene" es la próxima semana

            fecha_objetivo = ahora + datetime.timedelta(days=diferencia)
            print(f"📅 Próximo {dia}: {fecha_objetivo.strftime('%Y-%m-%d')}")

            # Buscar la hora
            match_hora = re.search(r"a las (\d{1,2})(?:[:\.](\d{1,2}))?\s*(de la tarde|de la mañana|pm|am)?", texto)
            hora = 9
            minuto = 0

            if match_hora:
                hora = int(match_hora.group(1))
                minuto = int(match_hora.group(2)) if match_hora.group(2) else 0
                periodo = match_hora.group(3)

                if periodo in ["de la tarde", "pm"] and hora < 12:
                    hora += 12
                if periodo in ["de la mañana", "am"] and hora >= 12:
                    hora -= 12

            fecha_final = fecha_objetivo.replace(hour=hora, minute=minuto, second=0, microsecond=0)

            if fecha_final > ahora:
                return fecha_final.strftime("%Y-%m-%d %H:%M")

    # Si no detecta día, intentar con dateparser como plan B
    fecha = dateparser.parse(texto, languages=["es"])
    if fecha and fecha > ahora:
        return fecha.strftime("%Y-%m-%d %H:%M")

    return None


# Esta función va FUERA, solita
def procesar_comando_fecha(comando):
    comando = comando.lower()
    ahora = datetime.datetime.now()

    if ("qué día es hoy" in comando 
        or "qué fecha es hoy" in comando 
        or "qué fecha estamos" in comando 
        or "de fecha estamos" in comando):
        
        hoy = ahora.strftime("%A, %d de %B de %Y")
        hablar(f"Hoy es {hoy}")
        return True

    patron = r"(qué fecha.*?|para qué día estamos|qué día cae).*?(lunes|martes|miércoles|miercoles|jueves|viernes|sábado|sabado|domingo)(.*?)(que viene|siguiente|se acerca|de la próxima semana|de la siguiente semana)?"
    match = re.search(patron, comando)

    if match:
        dia_texto = match.group(2)
        modificador = match.group(4) if match.group(4) else "que viene"

        hoy_numero = ahora.weekday()
        dia_objetivo_num = dias_semana[dia_texto]

        diferencia = (dia_objetivo_num - hoy_numero + 7) % 7
        if diferencia == 0 or "siguiente" in modificador or "de la próxima" in modificador or "de la siguiente" in modificador or "que viene" in modificador or "se acerca" in modificador:
            diferencia += 7

        fecha_objetivo = ahora + datetime.timedelta(days=diferencia)
        fecha_formato = fecha_objetivo.strftime("%A, %d de %B de %Y")

        hablar(f"Esa fecha es el {fecha_formato}")
        return True

    fecha = dateparser.parse(comando, languages=["es"])
    if fecha:
        fecha_formato = fecha.strftime("%A, %d de %B de %Y")
        hablar(f"Esa fecha es el {fecha_formato}")
        return True

    return False  # No se procesó el comando


   

def cargar_tareas():
    global tareas, agendados
    tareas.clear()
    agendados.clear()

    if not os.path.exists(archivo_agenda):
        return

    with open(archivo_agenda, "r", encoding="utf-8") as f:
        for linea in f:
            partes = linea.strip().split("|", 1)
            if len(partes) == 2:
                fecha_hora, descripcion = partes
                tareas.append(descripcion)
                agendados.append(fecha_hora)



def ejecutar_comando(comando, datos=None):
    comando = comando.lower().strip()
    comandos_personalizados = cargar_comandos_personalizados()

    # ------------------------------
    # ✅ Abrir webs registradas
    # ------------------------------
    for clave, url in comandos_web.items():
        if clave in comando:
            hablar(f"Abriendo {clave}")
            webbrowser.open(url)
            return

    # ------------------------------
    # ✅ Abrir programas
    # ------------------------------
    for clave, orden in comandos_programas.items():
        if clave in comando:
            hablar(f"Iniciando {clave}")
            subprocess.Popen(orden, shell=True)
            return

    # ------------------------------
    # ✅ Modo aprendizaje / preguntas
    # ------------------------------
    if comando in ["modo aprendizaje", "aprendizaje", "modo aprender"]:
        hablar("Entrando en modo Aprendizaje. Dime lo que quieres que aprenda, o di salir de aprendizaje.")
        return

    if comando in ["modo preguntas", "preguntas", "modo pregunta"]:
        hablar("Entrando en modo Preguntas. Puedes preguntarme lo que quieras, o decir salir de preguntas.")
        return

    # ------------------------------
    # ✅ Comandos personalizados
    # ------------------------------
    for clave, accion in comandos_personalizados.items():
        if clave in comando:
            hablar(f"Ejecutando {clave}")
            ejecutar_accion(accion)
            return

    # ------------------------------
    # ✅ Búsquedas en Google y YouTube mejoradas
    # ------------------------------
    if any(word in comando for word in ["busca", "búscame", "buscar", "pon", "reproduce", "reproducir"]):

        # Decide destino: YouTube o Google
        destino = "google"
        if "youtube" in comando or "video" in comando or "música" in comando:
            destino = "youtube"

        # Extrae la consulta limpia
        consulta = re.sub(r"(busca|búscame|buscar|pon|reproduce|reproducir|en\s+youtube|en\s+google)", "", comando).strip()

        if not consulta:
            hablar("¿Qué deseas buscar exactamente?")
            return

        # Construye URL y abre en navegador
        if destino == "google":
            url = f"https://www.google.com/search?q={consulta.replace(' ', '+')}"
            hablar(f"Buscando en Google: {consulta}")
        else:
            url = f"https://www.youtube.com/results?search_query={consulta.replace(' ', '+')}"
            hablar(f"Buscando en YouTube: {consulta}")

        webbrowser.open(url)
        return

    # ------------------------------
    # ✅ Agenda de tareas
    # ------------------------------
    if "agregar tarea" in comando:
        procesar_tarea()
        return

    if "mostrar tareas" in comando or "ver tareas" in comando:
        try:
            hilo_tareas = threading.Thread(target=mostrar_tareas_interfaz_seguro)
            hilo_tareas.start()
        except Exception as e:
            print(f"Error al mostrar las tareas: {e}")
            hablar("Ocurrió un problema al mostrar las tareas.")
        return

    if "qué tal es la tarea" in comando:
        cargar_tareas()
        descripcion = comando.replace("qué tal es la tarea", "").strip().lower()
        for i, tarea in enumerate(tareas):
            if descripcion in tarea.lower():
                hablar(f"La tarea {tarea} está programada para el {agendados[i]}")
                return
        hablar("No encontré esa tarea.")
        return

    # ------------------------------
    # ✅ Fecha y hora
    # ------------------------------
    if procesar_comando_fecha(comando):
        return

    if "qué hora es" in comando:
        hora = datetime.datetime.now().strftime("%H:%M")
        hablar(f"Son las {hora}")
        return

    # ------------------------------
    # ✅ Acciones del sistema
    # ------------------------------
    if "apagar computadora" in comando or "apagar pc" in comando:
        hablar("¿Estás seguro que deseas apagar la computadora? Responde sí o no.")
        respuesta = escuchar().lower()
        if "sí" in respuesta or "si" in respuesta:
            hablar("Apagando la computadora.")
            os.system("shutdown /s /t 5")
        else:
            hablar("Cancelando apagado.")
        return

    if "reiniciar computadora" in comando or "reiniciar pc" in comando:
        hablar("¿Estás seguro que deseas reiniciar la computadora? Responde sí o no.")
        respuesta = escuchar().lower()
        if "sí" in respuesta or "si" in respuesta:
            hablar("Reiniciando la computadora.")
            os.system("shutdown /r /t 5")
        else:
            hablar("Cancelando reinicio.")
        return

    if "suspender computadora" in comando or "suspender pc" in comando:
        hablar("¿Estás seguro que deseas suspender la computadora? Responde sí o no.")
        respuesta = escuchar().lower()
        if "sí" in respuesta or "si" in respuesta:
            hablar("Suspendiendo la computadora.")
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        else:
            hablar("Cancelando suspensión.")
        return

    if "revisar virus" in comando or "buscar virus" in comando or "detectar virus" in comando:
        hablar("Iniciando un análisis rápido en busca de virus.")
        os.system("start cmd /k \"cd %ProgramFiles%\\Windows Defender && MpCmdRun.exe -Scan -ScanType 1\"")
        return

    # ------------------------------
    # ✅ Si no coincide con ningún comando
    # ------------------------------
    hablar("No entendí ese comando.")


# Ejecutar acción personalizada
def ejecutar_accion(accion):
    os.system(accion)



# 🔁 Ahora definimos una función para iniciar el "main"



    


    

# Nada de esto debe estar afuera ↓
if __name__ == "__main__":
    print("Iniciando asistente...")
    iniciar_avatar()
    hilo_escuchar = threading.Thread(target=escuchar, daemon=True)
    hilo_escuchar.start()
    interfaz()
