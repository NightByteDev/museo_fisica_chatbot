import io
import json
import os
import re
import sys
import edge_tts
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from vosk import KaldiRecognizer, Model, SetLogLevel

SetLogLevel(-1)

RUTA_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(RUTA_BASE, "src"))

from gestor_dialogo import GestorDialogoMuseo

app = FastAPI(title="Museo de Ciencias - Sala de Fisica")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

gestor = GestorDialogoMuseo(
    ruta_modelo=os.path.join(RUTA_BASE, "models", "modelo_intenciones.joblib"),
    ruta_vectorizador=os.path.join(RUTA_BASE, "models", "vectorizador_tfidf.joblib"),
)

RUTA_VOSK = os.path.join(RUTA_BASE, "models", "vosk-model-small-es-0.42")
modelo_vosk = Model(RUTA_VOSK) if os.path.exists(RUTA_VOSK) else None

RUTA_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
app.mount("/static", StaticFiles(directory=RUTA_STATIC), name="static")

VOCES_BOT = {
    "lucy": "es-MX-DaliaNeural",
    "luuk": "es-MX-JorgeNeural",
}


class MensajeEntrada(BaseModel):
    mensaje: str


class SolicitudVoz(BaseModel):
    texto: str
    bot: str = "lucy"


@app.get("/")
def inicio():
    return FileResponse(os.path.join(RUTA_STATIC, "index.html"))


@app.post("/api/chat")
def chatear(datos: MensajeEntrada):
    return gestor.procesar_mensaje(datos.mensaje)


@app.post("/api/reiniciar")
def reiniciar():
    return gestor.reiniciar_conversacion()


@app.post("/api/voz")
async def generar_voz(datos: SolicitudVoz):
    texto_limpio = re.sub(r"\[.*?\]\s*", "", datos.texto).strip()
    voz = VOCES_BOT.get(datos.bot.lower(), VOCES_BOT["lucy"])

    comunicador = edge_tts.Communicate(texto_limpio, voz, rate="+4%")
    buffer_audio = io.BytesIO()

    async for chunk in comunicador.stream():
        if chunk["type"] == "audio":
            buffer_audio.write(chunk["data"])

    buffer_audio.seek(0)
    return StreamingResponse(buffer_audio, media_type="audio/mpeg")


@app.websocket("/ws/dictado")
async def websocket_dictado(websocket: WebSocket):
    await websocket.accept()
    if modelo_vosk is None:
        await websocket.send_json({"tipo": "error", "texto": "Modelo Vosk no encontrado en models/."})
        await websocket.close()
        return

    reconocedor = KaldiRecognizer(modelo_vosk, 16000)
    try:
        while True:
            audio_bytes = await websocket.receive_bytes()
            if reconocedor.AcceptWaveform(audio_bytes):
                res = json.loads(reconocedor.Result())
                texto_final = res.get("text", "").strip()
                if texto_final:
                    await websocket.send_json({"tipo": "final", "texto": texto_final})
            else:
                parcial = json.loads(reconocedor.PartialResult()).get("partial", "").strip()
                if parcial:
                    await websocket.send_json({"tipo": "parcial", "texto": parcial})
    except WebSocketDisconnect:
        pass