import { useEffect, useRef, useState } from "react";
import "./BarraEntrada.css";

const WS_DICTADO = "ws://127.0.0.1:8000/ws/dictado";

const PREGUNTAS_SUGERIDAS = [
  "¿Qué temas hay en esta sala?",
  "¿Qué es el efecto fotoeléctrico?",
  "¿Cuál es su fórmula matemática?",
  "¿Quién lo descubrió?",
  "Explícame el gato de Schrödinger",
  "¿Qué es un agujero negro?",
  "¿Qué diferencia hay entre fisión y fusión nuclear?",
];

function convertirAPcm16k(buffer, sampleRateOrigen) {
  if (sampleRateOrigen === 16000) {
    const salida = new Int16Array(buffer.length);
    for (let i = 0; i < buffer.length; i++) {
      const s = Math.max(-1, Math.min(1, buffer[i]));
      salida[i] = s < 0 ? s * 0x8000 : s * 0x7fff;
    }
    return salida;
  }

  const ratio = sampleRateOrigen / 16000;
  const nuevaLongitud = Math.round(buffer.length / ratio);
  const resultado = new Int16Array(nuevaLongitud);
  let offsetResultado = 0;
  let offsetBuffer = 0;

  while (offsetResultado < resultado.length) {
    const siguienteOffset = Math.round((offsetResultado + 1) * ratio);
    let suma = 0;
    let contador = 0;
    for (let i = offsetBuffer; i < siguienteOffset && i < buffer.length; i++) {
      suma += buffer[i];
      contador++;
    }
    const promedio = contador > 0 ? suma / contador : 0;
    const s = Math.max(-1, Math.min(1, promedio));
    resultado[offsetResultado] = s < 0 ? s * 0x8000 : s * 0x7fff;
    offsetResultado++;
    offsetBuffer = siguienteOffset;
  }

  return resultado;
}

export default function BarraEntrada({
  onEnviar,
  vozActiva,
  onToggleVoz,
  camaraActiva,
  onToggleCamara,
}) {
  const [texto, setTexto] = useState("");
  const [mostrarSugerencias, setMostrarSugerencias] = useState(false);
  const [escuchando, setEscuchando] = useState(false);
  const [avisoMic, setAvisoMic] = useState("");

  const wsRef = useRef(null);
  const audioCtxRef = useRef(null);
  const streamRef = useRef(null);
  const processorRef = useRef(null);
  const textoBaseRef = useRef("");

  const detenerDictado = () => {
    if (processorRef.current) {
      processorRef.current.disconnect();
      processorRef.current = null;
    }
    if (audioCtxRef.current) {
      audioCtxRef.current.close().catch(() => {});
      audioCtxRef.current = null;
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setEscuchando(false);
  };

  useEffect(() => {
    return () => detenerDictado();
  }, []);

  const iniciarDictadoEnVivo = async () => {
    setAvisoMic("");
    textoBaseRef.current = texto.trim();

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        },
      });

      const ws = new WebSocket(WS_DICTADO);
      ws.binaryType = "arraybuffer";

      ws.onopen = () => {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        const audioCtx = new AudioCtx();
        const source = audioCtx.createMediaStreamSource(stream);
        const processor = audioCtx.createScriptProcessor(4096, 1, 1);

        processor.onaudioprocess = (e) => {
          if (ws.readyState !== WebSocket.OPEN) return;
          const canal = e.inputBuffer.getChannelData(0);
          const pcm16 = convertirAPcm16k(canal, audioCtx.sampleRate);
          ws.send(pcm16.buffer);
        };

        source.connect(processor);
        processor.connect(audioCtx.destination);

        streamRef.current = stream;
        audioCtxRef.current = audioCtx;
        processorRef.current = processor;
        wsRef.current = ws;
        setEscuchando(true);
      };

      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.tipo === "error") {
          setAvisoMic(data.texto);
          detenerDictado();
          return;
        }

        const prefijo = textoBaseRef.current ? `${textoBaseRef.current} ` : "";
        if (data.tipo === "parcial") {
          setTexto(`${prefijo}${data.texto}`);
        } else if (data.tipo === "final") {
          const consolidado = `${prefijo}${data.texto}`.trim();
          textoBaseRef.current = consolidado;
          setTexto(consolidado);
        }
      };

      ws.onerror = () => {
        setAvisoMic("No se pudo conectar con el servicio de dictado en Python.");
        detenerDictado();
      };

      ws.onclose = () => {
        setEscuchando(false);
      };
    } catch {
      setAvisoMic("Permiso de micrófono bloqueado. Habilítalo en el candado de la barra URL.");
      detenerDictado();
    }
  };

  const toggleMicrofono = () => {
    if (escuchando) {
      detenerDictado();
    } else {
      iniciarDictadoEnVivo();
    }
  };

  const manejarSubmit = (e) => {
    e.preventDefault();
    if (!texto.trim()) return;
    if (escuchando) detenerDictado();
    onEnviar(texto);
    setTexto("");
    textoBaseRef.current = "";
    setMostrarSugerencias(false);
    setAvisoMic("");
  };

  const seleccionarSugerencia = (pregunta) => {
    if (escuchando) detenerDictado();
    onEnviar(pregunta);
    setTexto("");
    textoBaseRef.current = "";
    setMostrarSugerencias(false);
    setAvisoMic("");
  };

  return (
    <div className="floating-dock-container">
      {avisoMic && <div className="mic-notice-banner">{avisoMic}</div>}

      {mostrarSugerencias && (
        <div className="suggestions-popover">
          {PREGUNTAS_SUGERIDAS.map((item, idx) => (
            <button
              key={idx}
              type="button"
              className="suggestion-pill"
              onClick={() => seleccionarSugerencia(item)}
            >
              {item}
            </button>
          ))}
        </div>
      )}

      <form className="circular-input-bar" onSubmit={manejarSubmit}>
        <button
          type="button"
          className={`dock-icon-btn ${mostrarSugerencias ? "active-tips" : ""}`}
          onClick={() => setMostrarSugerencias((prev) => !prev)}
          title="Sugerencias de preguntas"
        >
          <span className="material-symbols-rounded">lightbulb</span>
        </button>

        <button
          type="button"
          className={`dock-icon-btn ${vozActiva ? "active-voice" : ""}`}
          onClick={onToggleVoz}
          title={vozActiva ? "Silenciar voz del guía" : "Activar voz del guía"}
        >
          <span className="material-symbols-rounded">
            {vozActiva ? "volume_up" : "volume_off"}
          </span>
        </button>

        <button
          type="button"
          className={`dock-icon-btn ${camaraActiva ? "active-cam" : ""}`}
          onClick={onToggleCamara}
          title={camaraActiva ? "Apagar sensor de cámara" : "Encender sensor de cámara"}
        >
          <span className="material-symbols-rounded">
            {camaraActiva ? "videocam" : "videocam_off"}
          </span>
        </button>

        <input
          type="text"
          className="dock-text-field"
          placeholder={
            escuchando
              ? "Escuchando en vivo..."
              : "Escribe o dicta tu consulta sobre física..."
          }
          value={texto}
          onChange={(e) => {
            setTexto(e.target.value);
            textoBaseRef.current = e.target.value;
          }}
        />

        <button
          type="button"
          className={`dock-icon-btn ${escuchando ? "active-mic" : ""}`}
          onClick={toggleMicrofono}
          title={escuchando ? "Apagar micrófono" : "Encender micrófono"}
        >
          <span className="material-symbols-rounded">
            {escuchando ? "mic" : "mic_off"}
          </span>
        </button>

        <button
          type="submit"
          className="dock-send-btn"
          title="Enviar mensaje"
        >
          <span className="material-symbols-rounded">send</span>
        </button>
      </form>
    </div>
  );
}