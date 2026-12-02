#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from gpiozero import Button
from signal import pause
import requests
from requests.auth import HTTPBasicAuth
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s: %(message)s')

# ====================== KONFIGURACJA ======================
DOMOTICZ_URL = "http://127.0.0.1:8080/json.htm"
IDX_LICZNIK = 50

IMPULSES_PER_LITER = 1          # ile impulsów = 1 litr (u Ciebie 1)
SEND_EVERY_N_IMPULSES = 1       # co ile impulsów wysyłać (1 = natychmiast)

USERNAME = "username"
PASSWORD = "password"
# ==========================================================

auth = HTTPBasicAuth(USERNAME, PASSWORD)

def create_counter():
    count = 0
    last_sent = 0

    def on_pulse():
        nonlocal count, last_sent
        count += 1
        logging.info(f"Impuls #{count}")

        if count - last_sent >= SEND_EVERY_N_IMPULSES:
            delta = count - last_sent                     # ile nowych impulsów
            liters = delta / IMPULSES_PER_LITER           # ile litrów do dodania

            # Dla Counter Incremental wysyłamy TYLKO przyrost
            url = (
                f"{DOMOTICZ_URL}?type=command&param=udevice"
                f"&idx={IDX_LICZNIK}"
                f"&nvalue=0"
                f"&svalue={liters}"
            )

            try:
                r = requests.get(url, auth=auth, timeout=5)
                r.raise_for_status()
                logging.info(f"Dodano +{liters} l  (łącznie impulsów: {count}) → HTTP {r.status_code}")
                last_sent = count
            except Exception as e:
                logging.error(f"Błąd wysyłania: {e}")

    return on_pulse


pulse_handler = create_counter()

btn = Button(18, bounce_time=0.3)          # 0.3 s debounce – możesz zmniejszyć jeśli za dużo gubi
btn.when_pressed = pulse_handler

logging.info("Licznik wodomierza (INCREMENTAL) uruchomiony – czekam na impulsy...")
pause()
