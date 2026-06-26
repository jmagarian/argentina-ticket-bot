# 🇦🇷 Bot de Entradas — Argentina Copa Mundial FIFA 2026

Monitorea `fifa.com/tickets` y te manda un WhatsApp al instante cuando hay entradas disponibles.

---

## Paso 1 — Activar CallMeBot (5 minutos)

CallMeBot es **gratuito** y no requiere tarjeta de crédito.

1. Abrí WhatsApp y agregá este contacto:
   - **Nombre:** CallMeBot
   - **Número:** +34 644 65 21 69

2. Mandále exactamente este mensaje:
   ```
   I allow callmebot to send me messages
   ```

3. En segundos te responde con tu **API Key** personal. Guardala.

> ⚠ Si no te responde en 2 minutos, mandá el mensaje de nuevo.

---

## Paso 2 — Subir el bot a Railway (gratis, corre 24/7)

### 2a. Crear cuenta en Railway
1. Entrá a [railway.app](https://railway.app) y creá una cuenta con tu GitHub.

### 2b. Subir el código
1. Creá un repositorio en GitHub y subí estos 3 archivos:
   - `bot.py`
   - `requirements.txt`
   - `railway.toml`

2. En Railway: **New Project → Deploy from GitHub repo** → seleccioná tu repo.

### 2c. Configurar las variables de entorno
En Railway, andá a tu proyecto → **Variables** → agregá:

| Variable | Valor |
|---|---|
| `WHATSAPP_NUMBER` | Tu número con código de país, sin `+`. Ej: `5491112345678` |
| `CALLMEBOT_APIKEY` | La API key que te mandó CallMeBot |
| `CHECK_INTERVAL` | `120` (verifica cada 2 minutos, podés bajarlo a `60`) |

### 2d. Deploy
Railway despliega automáticamente. En los logs vas a ver:
```
🇦🇷  Bot de Entradas - Argentina Copa Mundial 2026
🔍 Iniciando verificación...
```

Y vas a recibir un WhatsApp de confirmación.

---

## Alternativa: Correrlo en tu computadora

Si preferís correrlo localmente:

```bash
# 1. Instalá dependencias
pip install -r requirements.txt

# 2. Configurá las variables (Windows PowerShell)
$env:WHATSAPP_NUMBER="5491112345678"
$env:CALLMEBOT_APIKEY="tu-api-key"
$env:CHECK_INTERVAL="120"

# En Mac/Linux
export WHATSAPP_NUMBER="5491112345678"
export CALLMEBOT_APIKEY="tu-api-key"
export CHECK_INTERVAL="120"

# 3. Corré el bot
python bot.py
```

> ⚠ Si lo corrés en tu compu, necesitás tenerla encendida y conectada. Railway es mejor para 24/7.

---

## ¿Qué mensajes vas a recibir?

**Cuando hay entradas:**
```
🚨 ¡ENTRADAS DISPONIBLES! 🇦🇷⚽

📌 Entradas Argentina - FIFA 2026
🕐 15/06/2026 03:47

🔗 Comprá ahora:
https://www.fifa.com/tickets

Andá rápido, se agotan en minutos.
```

**Al iniciar el bot:**
```
🤖 Bot Argentina 2026 iniciado
Verificando cada 2 minuto(s).
Te aviso cuando haya entradas disponibles. 🇦🇷⚽
```

---

## Preguntas frecuentes

**¿Cuánto cuesta?**
Todo gratis: CallMeBot es gratuito, Railway tiene un tier gratuito suficiente para este bot.

**¿Cada cuánto verifica?**
Cada 2 minutos por defecto. Podés bajarlo a 60 segundos cambiando `CHECK_INTERVAL=60`.

**¿Y si FIFA cambia su sitio?**
El bot busca palabras clave como "buy now", "available", "comprar". Si FIFA cambia el diseño, puede que haya que ajustar las keywords en `bot.py` → sección `TARGETS`.

**¿Es legal hacer scraping a FIFA?**
El bot hace requests normales igual que cualquier browser. No sobrecarga el servidor (espera entre checks). Es para uso personal.
