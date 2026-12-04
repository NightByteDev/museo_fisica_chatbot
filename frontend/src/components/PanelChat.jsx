import { useEffect, useRef } from "react";
import "./PanelChat.css";

const NOMBRES_GUIA = {
  lucy: "Lucy",
  luuk: "Alejo",
};

export default function PanelChat({ mensajes, botActivo }) {
  const bottomRef = useRef(null);
  const nombreGuia = NOMBRES_GUIA[botActivo] || "Lucy";

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [mensajes]);

  return (
    <section className="chat-area-wrapper">
      <div className="museum-minimal-title">
        <h1>Museo de Ciencias — Sala de Física</h1>
      </div>

      <div className="messages-scroll">
        <div className="messages-column">
          {mensajes.map((msg, index) => (
            <div key={index} className={`bubble ${msg.tipo}`}>
              {msg.tipo === "bot" && (
                <span className="bot-sender-label">{msg.autor || nombreGuia}</span>
              )}
              {msg.texto}
              {msg.meta && (
                <span className="ia-diagnostics">
                  Intención: {msg.meta.intencion} | Confianza:{" "}
                  {(msg.meta.confianza * 100).toFixed(1)}% | Memoria:{" "}
                  {msg.meta.tema_actual}
                </span>
              )}
            </div>
          ))}
          <div ref={bottomRef} />
        </div>
      </div>
    </section>
  );
}