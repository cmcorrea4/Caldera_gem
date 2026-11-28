# Caldera B-201 con Levelbot · GitHub Codespaces

Gemelo digital de una caldera pirotubular de vapor (100 BHP, gas natural, 8 barg) con:
- **PIC-201**: control de presión moviendo el fuego del quemador (25–100 %).
- **LIC-201**: control de nivel de **1 elemento** o **3 elementos** (nivel + vapor FT-201 + agua FT-202),
  con esponjamiento (swell) y contracción (shrink) para ver por qué se usa el de 3 elementos.
- Secuencia simplificada del quemador: prepurga, encendido, fuego bajo, modulación, espera por PSH-201
  y bloqueos LSLL-201, PSHH-201 y falla de llama. PSV-201 a 10,3 barg.
- Levelbot, que lee la caldera en vivo y responde con OpenAI (api.interactivia.space) o con Ollama.

## Abrir en Codespaces
1. Sube esta carpeta a un repositorio nuevo de GitHub (incluida la carpeta oculta `.devcontainer`).
2. **Code → Codespaces → Create codespace on main**.
3. La primera vez instala Ollama y descarga `gemma3:4b` (unos 3,3 GB); tarda unos minutos.
4. El puerto **8000 (Caldera B-201)** se abre solo. Si no, pestaña **PUERTOS** → globo del puerto 8000.

## Prácticas sugeridas
| Práctica | Qué hacer | Qué observar |
|---|---|---|
| Swell con 1 elemento | Nivel → 1 elemento; Vapor y agua → Pico 80 % | El nivel sube primero y LV-201 cierra; luego el nivel cae |
| Swell con 3 elementos | Nivel → 3 elementos; repetir el salto | LV-201 abre en cuanto sube el vapor; desviación menor |
| Carga baja | Demanda 15 % | El quemador llega a PSH-201, espera y reinicia con prepurga |
| Bomba disparada | Instructor → Disparo de P-201 | El nivel cae hasta LSLL-201 y el quemador se bloquea |
| Incrustación | Instructor → Incrustación | Sube la chimenea TT-203 y el fuego para la misma carga |
| Fuga no medida | Instructor → Fuga de vapor | Agua FT-202 > vapor FT-201 con el nivel estable |

Usa la vista **Interior** (o el botón **Corte**) para ver el agua, los tubos, la llama y las burbujas.

## Estructura
```
.devcontainer/devcontainer.json   máquina de 4 núcleos y 16 GB, puerto 8000
.devcontainer/instalar.sh         una vez: instala Ollama y descarga el modelo
.devcontainer/iniciar.sh          en cada arranque: levanta Ollama y servidor.py
servidor.py                       entrega la página y reenvía /ollama y /openai
caldera-levelbot/                 index.html + Models/levelbot.glb
```

## Sin Codespaces
`python servidor.py` y abre `http://localhost:8000`. También sirve la carpeta `caldera-levelbot`
en cualquier servidor estático; en ese caso Levelbot llama directo a la API y a `http://localhost:11434`.

## Consola remota
Abre la misma dirección con `#remoto` al final en otra pestaña del mismo navegador.
En la caldera, panel **Enlace**, pasa el mando a Remoto.

## Comandos útiles (terminal del Codespace)
```
bash .devcontainer/iniciar.sh          # reinicia Ollama y el servidor
ollama list                            # modelos descargados
tail -f .logs/servidor.log             # peticiones de la página
```
Detén el Codespace cuando no lo uses: consume la cuota mensual de horas.
