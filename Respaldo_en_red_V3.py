import os
import shutil
import socket
import subprocess
import time
from datetime import datetime
import Envio_Correo 

# --- CONFIGURACIÓN ---
DESTINO_RED = r"\\backup\F"
EMAIL_DESTINO = "jorge.lopez@peliculasutiles.com"
USUARIO = os.environ.get("USERNAME", "desconocido")
RUTA_BASE = os.path.expanduser("~")

CARPETAS_ORIGEN = {
    "Documentos": os.path.join(RUTA_BASE, "Documents"),
    "Descargas": os.path.join(RUTA_BASE, "Downloads"),
    "Escritorio": os.path.join(RUTA_BASE, "Desktop"),
    "Outlook": os.path.join(RUTA_BASE, "AppData", "Local", "Microsoft", "Outlook")
}

registro_log = []

def agregar_log(mensaje):
    timestamp = datetime.now().strftime("%d/%b/%Y %H:%M:%S.%f")[:-2]
    linea = f"{timestamp} {mensaje}"
    registro_log.append(linea)
    print(linea)

def cerrar_outlook():
    """Intenta cerrar Outlook para liberar archivos .pst antes de copiar."""
    agregar_log("Verificando estado de Outlook...")
    try:
        subprocess.run(
            ["taskkill", "/F", "/IM", "outlook.exe", "/T"],
            capture_output=True,
            creationflags=0x08000000
        )
        time.sleep(3)
        agregar_log("-> Intento de cierre de Outlook finalizado.")
    except Exception as e:
        agregar_log(f"-> Error al intentar cerrar Outlook: {e}")

def copiar_si_es_nuevo(src, dst):
    if not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst) 
        return True
    return False

def realizar_respaldo():
    nombre_equipo = socket.gethostname()
    
    # Verificación de Red
    if not os.path.exists(DESTINO_RED):
        agregar_log("ERROR FATAL: Sin acceso a la red. No se realizó el respaldo.")
        enviar_correo(nombre_equipo)
        return

    inicio = datetime.now()
    agregar_log("Se ha iniciado el proceso de respaldo.")
    cerrar_outlook()
    
    for nombre, ruta in CARPETAS_ORIGEN.items():
        if not os.path.exists(ruta):
            agregar_log(f"INFO - Carpeta '{nombre}' no encontrada en este equipo, se omite.")
            continue
        
        destino_final = os.path.join(DESTINO_RED, nombre_equipo, nombre)
        archivos_copiados = 0
        errores_carpeta = 0
        
        for raiz, carpetas, archivos in os.walk(ruta):
            for archivo in archivos:
                if nombre == "Outlook" and not archivo.lower().endswith(".pst"):
                    continue
                
                ruta_completa_src = os.path.join(raiz, archivo)
                rel_path = os.path.relpath(ruta_completa_src, ruta)
                ruta_completa_dst = os.path.join(destino_final, rel_path)
                
                try:
                    if copiar_si_es_nuevo(ruta_completa_src, ruta_completa_dst):
                        archivos_copiados += 1
                except OSError as e:
                    if getattr(e, 'winerror', None) == 112:
                        agregar_log("ALERTA CRÍTICA: El servidor de red se quedó SIN ESPACIO.")
                        enviar_correo(nombre_equipo)
                        return
                    else:
                        agregar_log(f"ERROR al copiar '{archivo}': {e}")
                        errores_carpeta += 1
                except Exception as e:
                    agregar_log(f"ERROR al copiar '{archivo}': {e}")
                    errores_carpeta += 1                  
        if errores_carpeta > 0:
            agregar_log(f"X - Respaldo de {nombre} finalizado con {errores_carpeta} errores.")
        elif archivos_copiados > 0:
            agregar_log(f"OK - Se actualizaron {archivos_copiados} archivos en {nombre}.")
        else:
            agregar_log(f"OK - {nombre} ya estaba actualizado.")    
    duracion = datetime.now() - inicio
    agregar_log(f"Proceso finalizado. Duración total: {duracion}")
    enviar_correo(nombre_equipo)

def enviar_correo(equipo):
    cabecera = "Se le comunica que se realizó el respaldo\n----------------------------------------------------\n"
    pie = "\n---------------------------------------------------\nGracias por utilizar los sistemas de respaldo.\nNo responder a este correo.\nGracias..."
    resumen = "\n".join(registro_log)
    contenido = f"{cabecera}Equipo: {equipo}\nResumen:\n{resumen}{pie}"
    asunto = f"Reporte de Respaldo - {equipo}"
    
    try:
        Envio_Correo.enviar_correo(
            destinatario=EMAIL_DESTINO,
            asunto=asunto,
            cuerpo=contenido
        )
        print("Correo enviado exitosamente.")
    except Exception as e:
        print(f"Error al enviar correo: {e}")

# --- IMPORTANTE: Estas dos líneas deben estar pegadas al borde izquierdo ---
if __name__ == "__main__":
    realizar_respaldo()