import smtplib
import ssl
import sys
import configparser
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os

_base = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
_cfg = configparser.ConfigParser()
_cfg.read(os.path.join(_base, "config.ini"))

def enviar_correo(
    destinatario: str,
    asunto: str,
    cuerpo: str,
    adjuntos: list = None,
    es_html: bool = False
):
    """
    Envía un correo usando la cuenta empresarial.
    Args:
        destinatario: Correo del destinatario (o lista separada por comas)
        asunto:       Asunto del correo
        cuerpo:       Contenido del mensaje
        adjuntos:     Lista de rutas de archivos a adjuntar (opcional)
        es_html:      True si el cuerpo es HTML, False para texto plano
    """
    # ── Configuración ──────────────────────────────────────────
    REMITENTE = _cfg["SMTP"]["usuario"]
    PASSWORD  = _cfg["SMTP"]["password"]
    SERVIDOR  = _cfg["SMTP"]["servidor"]
    PUERTO    = int(_cfg["SMTP"]["puerto"])
    # ── Construir mensaje ──────────────────────────────────────
    msg = MIMEMultipart()
    msg["From"]    = REMITENTE
    msg["To"]      = destinatario
    msg["Subject"] = asunto
    tipo_mime = "html" if es_html else "plain"
    msg.attach(MIMEText(cuerpo, tipo_mime, "utf-8"))
    # ── Adjuntos (opcional) ────────────────────────────────────
    if adjuntos:
        for ruta in adjuntos:
            if not os.path.exists(ruta):
                print(f"Advertencia: El archivo adjunto no existe: {ruta}")
                continue
            with open(ruta, "rb") as f:
                parte = MIMEBase("application", "octet-stream")
                parte.set_payload(f.read())
            encoders.encode_base64(parte)
            parte.add_header(
                "Content-Disposition",
                f'attachment; filename="{os.path.basename(ruta)}"'
            )
            msg.attach(parte)
    # ── Envío con SSL/TLS ──────────────────────────────────────
    contexto = ssl.create_default_context()
    try:
        with smtplib.SMTP_SSL(SERVIDOR, PUERTO, context=contexto, timeout=15) as servidor:
            servidor.login(REMITENTE, PASSWORD)
            servidor.sendmail(REMITENTE, destinatario.split(","), msg.as_string())
        print(f"OK: Correo enviado a {destinatario}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("Error de autenticacion: verifica usuario y contrasena")
    except smtplib.SMTPConnectError:
        print("No se pudo conectar al servidor SMTP")
    except Exception as e:
        print(f"Error inesperado: {e}")
    return False

if __name__ == "__main__":
        enviar_correo(
         destinatario="jorge.lopez@peliculasutiles.com", 
           asunto="Respaldo Automatico (Test)",
            cuerpo="registro_log ",
            es_html=True
     )
        
