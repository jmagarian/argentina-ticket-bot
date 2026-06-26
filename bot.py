"""
🇦🇷 Bot de Entradas - Argentina Copa Mundial FIFA 2026
Monitorea disponibilidad en fifa.com/tickets y notifica por WhatsApp via CallMeBot
"""

import os
import time
import logging
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import quote

# ── Configuración ────────────────────────────────────────────────────────────
WHATSAPP_NUMBER = os.environ.get("WHATSAPP_NUMBER", "")   # Ej: 5491112345678
CALLMEBOT_APIKEY = os.environ.get("CALLMEBOT_APIKEY", "") # Clave que te da CallMeBot
CHECK_INTERVAL   = int(os.environ.get("CHECK_INTERVAL", "120"))  # segundos entre checks

# URLs a monitorear en fifa.com/tickets
# El bot busca palabras clave de disponibilidad en cada página
TARGETS = [
    {
        "name": "Entradas Argentina - FIFA 2026",
        "url": "https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/tickets",
        "keywords_available": ["buy now", "comprar", "available", "disponible", "add to cart", "select tickets"],
        "keywords_sold_out":  ["sold out", "agotado", "no tickets available", "waitlist"],
    },
    {
        "name": "FIFA Tickets - Página principal",
        "url": "https://www.fifa.com/tickets",
        "keywords_available": ["buy now", "comprar", "available", "disponible"],
        "keywords_sold_out":  ["sold out", "agotado"],
    },
]

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

# ── Estado anterior (evita notificaciones repetidas) ─────────────────────────
previous_status: dict[str, str] = {}


# ── Funciones principales ─────────────────────────────────────────────────────

def send_whatsapp(message: str) -> bool:
    """Envía un mensaje de WhatsApp vía CallMeBot."""
    if not WHATSAPP_NUMBER or not CALLMEBOT_APIKEY:
        log.warning("⚠ WHATSAPP_NUMBER o CALLMEBOT_APIKEY no configurados.")
        return False
    try:
        encoded = quote(message)
        url = (
            f"https://api.callmebot.com/whatsapp.php"
            f"?phone={WHATSAPP_NUMBER}&text={encoded}&apikey={CALLMEBOT_APIKEY}"
        )
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            log.info("✅ WhatsApp enviado correctamente.")
            return True
        else:
            log.error(f"❌ Error CallMeBot: {resp.status_code} - {resp.text[:200]}")
            return False
    except Exception as e:
        log.error(f"❌ Excepción al enviar WhatsApp: {e}")
        return False


def check_availability(target: dict) -> str:
    """
    Verifica la disponibilidad en la URL del target.
    Retorna: 'available', 'sold_out', 'unknown'
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "es-AR,es;q=0.9,en;q=0.8",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    try:
        resp = requests.get(target["url"], headers=headers, timeout=20)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text(separator=" ").lower()

        for kw in target["keywords_available"]:
            if kw.lower() in text:
                return "available"
        for kw in target["keywords_sold_out"]:
            if kw.lower() in text:
                return "sold_out"
        return "unknown"

    except requests.exceptions.HTTPError as e:
        log.warning(f"HTTP error en {target['url']}: {e}")
        return "error"
    except Exception as e:
        log.warning(f"Error al verificar {target['url']}: {e}")
        return "error"


def format_alert(target: dict, status: str) -> str:
    """Formatea el mensaje de alerta para WhatsApp."""
    now = datetime.now().strftime("%d/%m/%Y %H:%M")
    if status == "available":
        return (
            f"🚨 *¡ENTRADAS DISPONIBLES!* 🇦🇷⚽\n\n"
            f"📌 {target['name']}\n"
            f"🕐 {now}\n\n"
            f"🔗 Comprá ahora:\n{target['url']}\n\n"
            f"_Andá rápido, se agotan en minutos._"
        )
    elif status == "sold_out":
        return (
            f"😔 *Sin entradas disponibles*\n"
            f"📌 {target['name']}\n"
            f"🕐 {now}\n"
            f"Seguimos monitoreando..."
        )
    return ""


def run_check_cycle():
    """Ejecuta un ciclo completo de verificación para todos los targets."""
    log.info(f"🔍 Iniciando verificación ({len(TARGETS)} páginas)...")
    alerts_sent = 0

    for target in TARGETS:
        status = check_availability(target)
        prev   = previous_status.get(target["name"], "unknown")
        log.info(f"  [{status.upper()}] {target['name']}")

        # Solo notificar si el estado cambió Y hay disponibilidad
        if status != prev:
            previous_status[target["name"]] = status
            if status == "available":
                msg = format_alert(target, status)
                send_whatsapp(msg)
                alerts_sent += 1
            elif status == "sold_out" and prev == "available":
                # Aviso si se agotaron después de estar disponibles
                msg = format_alert(target, status)
                send_whatsapp(msg)

        # Pausa entre requests para no saturar el servidor
        time.sleep(3)

    log.info(f"✅ Ciclo completo. Alertas enviadas: {alerts_sent}. Próximo en {CHECK_INTERVAL}s.")


def main():
    log.info("=" * 55)
    log.info("🇦🇷  Bot de Entradas - Argentina Copa Mundial 2026")
    log.info("=" * 55)

    # Validación inicial
    if not WHATSAPP_NUMBER or not CALLMEBOT_APIKEY:
        log.error("❌ Configurá WHATSAPP_NUMBER y CALLMEBOT_APIKEY en las variables de entorno.")
        log.error("   Ver README.md para instrucciones.")
        return

    # Mensaje de inicio
    send_whatsapp(
        f"🤖 *Bot Argentina 2026 iniciado*\n"
        f"Verificando cada {CHECK_INTERVAL // 60} minuto(s).\n"
        f"Te aviso cuando haya entradas disponibles. 🇦🇷⚽"
    )

    # Loop principal
    while True:
        try:
            run_check_cycle()
        except KeyboardInterrupt:
            log.info("🛑 Bot detenido por el usuario.")
            break
        except Exception as e:
            log.error(f"Error inesperado en el ciclo: {e}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
