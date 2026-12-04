import { useCallback, useRef, useState } from "react";
import EscenarioVtuber from "./components/EscenarioVtuber";
import PanelChat from "./components/PanelChat";
import BarraEntrada from "./components/BarraEntrada";
import "./App.css";

const API_BASE = "http://127.0.0.1:8000";

const NOMBRES_GUIA = {
  lucy: "Lucy",
  luuk: "Alejo",
};

export default function App() {
  const [botActivo, setBotActivo] = useState("lucy");
  const [vozActiva, setVozActiva] = useState(true);
  const [camaraActiva, setCamaraActiva] = useState(false);
  const [hablando, setHablando] = useState(false);

  const [estadoMuseo, setEstadoMuseo] = useState({
    zona: "Recepción de Sala",
    tema_actual: "Ninguno",
    turno: 0,
  });

  const [mensajes, setMensajes] = useState([
    {
      tipo: "bot",
      autor: "Lucy",
      texto:
        "Bienvenido a la Sala de Física. Soy Lucy, tu guía virtual. Puedes preguntarme sobre mecánica, energía, electromagnetismo o física cuántica.",
    },
  ]);

  const audioRef = useRef(null);

  const detenerAudio = () => {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current = null;
    }
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    setHablando(false);
  };

  const reproducirVoz = useCallback(
    async (textoRespuesta, botSeleccionado = botActivo) => {
      detenerAudio();

      if (!vozActiva) {
        setHablando(true);
        const duracionMs = Math.min(3500, Math.max(1200, textoRespuesta.length * 32));
        setTimeout(() => setHablando(false), duracionMs);
        return;
      }

      try {
        const res = await fetch(`${API_BASE}/api/voz`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ texto: textoRespuesta, bot: botSeleccionado }),
        });

        if (!res.ok) throw new Error("Error generando audio neuronal");

        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const audio = new Audio(url);
        audioRef.current = audio;

        audio.onplay = () => setHablando(true);
        audio.onended = () => {
          setHablando(false);
          URL.revokeObjectURL(url);
        };
        audio.onerror = () => setHablando(false);

        await audio.play();
      } catch {
        if ("speechSynthesis" in window) {
          const limpio = textoRespuesta.replace(/\[.*?\]\s*/g, "");
          const utter = new SpeechSynthesisUtterance(limpio);
          utter.lang = "es-MX";
          utter.pitch = botSeleccionado === "lucy" ? 1.15 : 0.85;
          utter.onstart = () => setHablando(true);
          utter.onend = () => setHablando(false);
          window.speechSynthesis.speak(utter);
        }
      }
    },
    [vozActiva, botActivo]
  );

  const enviarMensaje = async (textoUsuario) => {
    const nombreGuia = NOMBRES_GUIA[botActivo] || "Lucy";
    setMensajes((prev) => [...prev, { tipo: "user", texto: textoUsuario }]);

    try {
      const res = await fetch(`${API_BASE}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mensaje: textoUsuario }),
      });
      const data = await res.json();

      setMensajes((prev) => [
        ...prev,
        {
          tipo: "bot",
          autor: nombreGuia,
          texto: data.respuesta,
          meta: data,
        },
      ]);

      setEstadoMuseo({
        zona: data.zona || "Sala de Física",
        tema_actual: data.tema_actual || "General",
        turno: data.turno ?? 0,
      });

      reproducirVoz(data.respuesta, botActivo);
    } catch {
      setMensajes((prev) => [
        ...prev,
        {
          tipo: "bot",
          autor: nombreGuia,
          texto:
            "No pude conectar con el servidor de Python. Verifica que uvicorn esté ejecutándose en el puerto 8000.",
        },
      ]);
    }
  };

  const manejarCambiarBot = (nuevoBot) => {
    if (nuevoBot === botActivo) return;
    detenerAudio();
    setBotActivo(nuevoBot);
    const nombre = NOMBRES_GUIA[nuevoBot] || "Lucy";
    const saludoCambio = `Hola, ahora te atiende ${nombre}. Continuamos en el mismo punto de nuestro recorrido por la Sala de Física.`;
    setMensajes((prev) => [
      ...prev,
      { tipo: "bot", autor: nombre, texto: saludoCambio },
    ]);
    reproducirVoz(saludoCambio, nuevoBot);
  };

  const manejarReiniciar = async () => {
    detenerAudio();
    const nombre = NOMBRES_GUIA[botActivo] || "Lucy";
    try {
      const res = await fetch(`${API_BASE}/api/reiniciar`, { method: "POST" });
      const data = await res.json();
      setMensajes([{ tipo: "bot", autor: nombre, texto: data.respuesta }]);
      setEstadoMuseo({
        zona: "Recepción de Sala",
        tema_actual: "Ninguno",
        turno: 0,
      });
      reproducirVoz(data.respuesta, botActivo);
    } catch {
      setMensajes([
        {
          tipo: "bot",
          autor: nombre,
          texto: "Conversación reiniciada localmente.",
        },
      ]);
    }
  };

  const manejarDeteccionPersona = useCallback(() => {
    const nombre = NOMBRES_GUIA[botActivo] || "Lucy";
    const saludoVisual = `Hola, veo que te has acercado al módulo. Soy ${nombre}, bienvenido a la Sala de Física. ¿Qué fenómeno te gustaría explorar?`;
    setMensajes((prev) => [
      ...prev,
      { tipo: "bot", autor: nombre, texto: saludoVisual },
    ]);
    reproducirVoz(saludoVisual, botActivo);
  }, [botActivo, reproducirVoz]);

  const manejarToggleVoz = () => {
    if (vozActiva) detenerAudio();
    setVozActiva((prev) => !prev);
  };

  return (
    <div className="app-layout">
      <EscenarioVtuber
        botActivo={botActivo}
        onCambiarBot={manejarCambiarBot}
        onReiniciar={manejarReiniciar}
        hablando={hablando}
        camaraActiva={camaraActiva}
        onDeteccionPersona={manejarDeteccionPersona}
        estadoMuseo={estadoMuseo}
      />

      <main className="right-workspace">
        <PanelChat mensajes={mensajes} botActivo={botActivo} />

        <BarraEntrada
          onEnviar={enviarMensaje}
          vozActiva={vozActiva}
          onToggleVoz={manejarToggleVoz}
          camaraActiva={camaraActiva}
          onToggleCamara={() => setCamaraActiva((prev) => !prev)}
        />
      </main>
    </div>
  );
}