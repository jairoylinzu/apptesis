# Finca Lolita — simulación local con API Python

Esta versión permite ver la interfaz y las gráficas localmente sin ESP32 ni sensores físicos. La API genera datos ficticios y acepta controles simulados.

## Requisitos
- macOS Catalina o cualquier equipo con Python 3.
- No requiere Node.js ni instalar paquetes de Python.

## Iniciar
1. Descomprime `Finca_Lolita_API_Simulacion.zip`.
2. Abre Terminal y entra en la carpeta `Finca_Lolita_API_Simulacion`.
3. Ejecuta: `python3 server.py`
4. Abre en el navegador: `http://127.0.0.1:8000`
5. Deja la Terminal abierta mientras utilizas el panel.
6. Para detener el servidor pulsa `Ctrl+C`.

## Probar la API
- `http://127.0.0.1:8000/api/telemetry` — lectura actual simulada.
- `http://127.0.0.1:8000/api/history` — historial de lecturas que ha generado el servidor.
- `http://127.0.0.1:8000/api/status` — estado de control.

Los controles web envían `POST /api/control` con JSON. Por ejemplo:
`{"pump":true}` o `{"auto":true,"low":35,"high":60}`.

## Notas
- Los datos son artificiales y no representan mediciones reales.
- El servidor escucha solo en `127.0.0.1`, así que está limitado a tu computadora.
- Es un prototipo didáctico, no seguro para exponer a internet.
- No controla equipos físicos ni reemplaza el firmware del ESP32.
- La API conserva el historial solo en memoria mientras el servidor está ejecutándose.
- En el siguiente paso se puede sustituir la función de simulación por datos recibidos del ESP32 vía MQTT o guardar lecturas en SQLite.
