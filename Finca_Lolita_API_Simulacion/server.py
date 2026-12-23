#!/usr/bin/env python3
"""API local de simulación para Finca Lolita. Solo usa la biblioteca estándar de Python."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
from datetime import datetime
import json, random, os, time

ROOT = os.path.dirname(os.path.abspath(__file__))
state = {"humidity": 49, "temperature": 27.8, "airHumidity": 78, "pump": False,
         "auto": False, "low": 35, "high": 60, "raw": 2300}
history = []
last_event = None

def timestamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")

def make_telemetry():
    # Variación suave para simular un cultivo, sin saltos completamente aleatorios.
    drift = random.choice([-3, -2, -1, 0, 0, 1, 2, 3])
    state["humidity"] = max(10, min(90, state["humidity"] + drift + (2 if state["pump"] else 0)))
    state["temperature"] = round(max(20, min(35, state["temperature"] + random.uniform(-0.3, 0.3))), 1)
    state["airHumidity"] = round(max(40, min(98, state["airHumidity"] + random.uniform(-1.2, 1.2))), 1)
    # ADC ficticio inverso para ilustrar un FC-28; no es calibración real.
    state["raw"] = int(3200 - (state["humidity"] / 100) * 1800)
    if state["auto"]:
        if state["humidity"] < state["low"]:
            state["pump"] = True
        elif state["humidity"] >= state["high"]:
            state["pump"] = False
    item = {
        "timestamp": timestamp(),
        "humidity": int(state["humidity"]),
        "raw": state["raw"],
        "temperature": state["temperature"],
        "airHumidity": state["airHumidity"],
        "pump": state["pump"],
        "auto": state["auto"],
        "low": state["low"],
        "high": state["high"],
        "sensors": [
            {"name": "Sensor de suelo 1", "type": "soil", "value": int(state["humidity"]), "unit": "%", "detail": "Punto de prueba A · ADC simulado"},
            {"name": "Sensor de suelo 2", "type": "soil", "value": max(0, min(100, int(state["humidity"] + random.randint(-7, 7)))), "unit": "%", "detail": "Punto de prueba B · dato simulado"},
            {"name": "Sensor de suelo 3", "type": "soil", "value": max(0, min(100, int(state["humidity"] + random.randint(-5, 5)))), "unit": "%", "detail": "Punto de prueba C · dato simulado"},
            {"name": "DHT22 · Ambiente", "type": "air", "value": state["temperature"], "unit": " °C", "detail": "Temperatura del aire; HR: " + str(state["airHumidity"]) + "%"}
        ]
    }
    history.append({"timestamp": item["timestamp"], "humidity": item["humidity"]})
    del history[:-500]
    return item

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/telemetry":
            self.send_json(make_telemetry())
        elif path == "/api/history":
            self.send_json({"items": history})
        elif path == "/api/status":
            self.send_json(state)
        else:
            super().do_GET()

    def do_POST(self):
        global last_event
        path = urlparse(self.path).path
        if path != "/api/control":
            self.send_json({"error": "Ruta no encontrada"}, 404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            self.send_json({"error": "JSON inválido"}, 400)
            return
        message = "Configuración actualizada"
        if "low" in payload or "high" in payload:
            low = int(payload.get("low", state["low"]))
            high = int(payload.get("high", state["high"]))
            if not (0 <= low < high <= 100):
                self.send_json({"error": "Umbrales inválidos: se requiere 0 <= mínimo < máximo <= 100"}, 400)
                return
            state["low"], state["high"] = low, high
        if "auto" in payload:
            state["auto"] = bool(payload["auto"])
            message = "Modo automático simulado " + ("activado" if state["auto"] else "desactivado")
        if "pump" in payload:
            if not state["auto"] or not payload["pump"]:
                state["pump"] = bool(payload["pump"])
                message = "Bomba simulada " + ("encendida" if state["pump"] else "apagada")
            else:
                message = "Encendido manual ignorado mientras el modo automático está activo"
        last_event = message
        self.send_json({"ok": True, "message": message, "state": state})

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.log_date_time_string(), fmt % args))

if __name__ == "__main__":
    print("Finca Lolita API simulada")
    print("Web:     http://127.0.0.1:8000")
    print("API:     http://127.0.0.1:8000/api/telemetry")
    print("Historial: http://127.0.0.1:8000/api/history")
    print("Detén el servidor con Ctrl+C.")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
