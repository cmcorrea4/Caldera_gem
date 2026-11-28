#!/usr/bin/env python3
"""Servidor de la caldera B-201 con Levelbot.

- Entrega los archivos de la carpeta caldera-levelbot (index.html y Models/levelbot.glb).
- Reenvía /ollama/...  -> Ollama local (por defecto http://127.0.0.1:11434/)
- Reenvía /openai/...  -> API de Interactivia (por defecto https://api.interactivia.space/)

Como todo sale por el mismo puerto, el navegador no necesita CORS ni puertos públicos.
Uso:  python3 servidor.py            (puerto 8000)
      PORT=9000 python3 servidor.py
"""
import http.server
import json
import os
import urllib.error
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, "caldera-levelbot")
PUERTO = int(os.environ.get("PORT", "8000"))
DESTINOS = {
    "/ollama/": os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434/"),
    "/openai/": os.environ.get("OPENAI_PROXY", "https://api.interactivia.space/"),
}
CABECERAS_REENVIADAS = ("content-type", "authorization", "accept")


class Manejador(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".glb": "model/gltf-binary", ".js": "text/javascript"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=RAIZ, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def _responder(self, codigo, datos, tipo="application/json"):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def _reenviar(self):
        for prefijo, destino in DESTINOS.items():
            if not self.path.startswith(prefijo):
                continue
            url = destino + self.path[len(prefijo):]
            largo = int(self.headers.get("Content-Length") or 0)
            cuerpo = self.rfile.read(largo) if largo else None
            cabeceras = {k: v for k, v in self.headers.items() if k.lower() in CABECERAS_REENVIADAS}
            cabeceras["User-Agent"] = "caldera-levelbot/1.0"
            peticion = urllib.request.Request(url, data=cuerpo, headers=cabeceras, method=self.command)
            try:
                with urllib.request.urlopen(peticion, timeout=300) as r:
                    self._responder(r.status, r.read(), r.headers.get("Content-Type", "application/json"))
            except urllib.error.HTTPError as e:
                self._responder(e.code, e.read(), e.headers.get("Content-Type", "application/json"))
            except Exception as e:  # servicio caído o inalcanzable
                msg = {"error": f"No se pudo contactar {destino}: {e}"}
                self._responder(502, json.dumps(msg, ensure_ascii=False).encode("utf-8"))
            return True
        return False

    def do_GET(self):
        if not self._reenviar():
            super().do_GET()

    def do_POST(self):
        if not self._reenviar():
            self._responder(404, b'{"error":"ruta no encontrada"}')

    def log_message(self, fmt, *args):
        codigo = str(args[1]) if len(args) > 1 else ""
        if self.path.startswith(("/ollama/", "/openai/")) or codigo.startswith(("4", "5")):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    servidor = http.server.ThreadingHTTPServer(("0.0.0.0", PUERTO), Manejador)
    print(f"Caldera B-201 en http://localhost:{PUERTO}  (archivos: {RAIZ})", flush=True)
    for prefijo, destino in DESTINOS.items():
        print(f"  {prefijo:9s} -> {destino}", flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
