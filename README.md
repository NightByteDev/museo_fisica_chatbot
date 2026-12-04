# Museo de Ciencias — Sala de Física (Guía Virtual Conversacional 3D)

Asistente conversacional orientado a tareas para la **Sala de Física** de un museo de ciencias. Combina clasificación supervisada de intenciones (**TF-IDF + Regresión Logística / Multinomial Naive Bayes**), gestión de diálogo con memoria contextual multi-turno, reconocimiento de voz offline en tiempo real (**Vosk**), síntesis de voz neuronal (**edge-tts**) y una interfaz web en **React + Three.js (`@pixiv/three-vrm`)** con dos guías virtuales 3D (**Lucy** y **Alejo**).

## Organización del Repositorio

```text
museo_fisica_chatbot/
├── data/                                 # Conjuntos de datos etiquetados
│   ├── dataset_entrenamiento.csv         # 240 ejemplos balanceados (12 clases)
│   └── dataset_prueba.csv                # 60 ejemplos de evaluación independiente
├── src/                                  # Preparación de datos, entrenamiento y diálogo
│   ├── preprocesamiento.py               # Normalización Unicode NFD y limpieza de texto
│   ├── entrenar.py                       # Entrenamiento y serialización de modelos
│   ├── base_conocimiento.py              # Fichas científicas verificadas (4 zonas)
│   └── gestor_dialogo.py                 # Máquina de estados, memoria y filtros de dominio
├── models/                               # Modelos serializados listos para inferencia
│   ├── modelo_intenciones.joblib
│   └── vectorizador_tfidf.joblib
├── notebooks/                            # Evaluación experimental y métricas
│   └── experimentacion_pln.ipynb
├── web_vtuber/                           # Backend FastAPI (REST + WebSocket Vosk)
│   └── app.py
├── frontend/                             # Interfaz web React + Vite + Three.js VRM
├── requirements.txt                      # Dependencias de Python
└── README.md                             # Documentación, instalación y ejemplos
```

## Instrucciones de Instalación

Requisitos previos: **Python 3.10+** y **Node.js 18+**.

### 1. Entorno Python y dependencias
```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Modelo acústico offline para dictado por voz (Vosk)
```bash
cd models
wget [https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip](https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip)
unzip vosk-model-small-es-0.42.zip
rm vosk-model-small-es-0.42.zip
cd ..
```

### 3. Dependencias de la interfaz web (React)
```bash
cd frontend
npm install
cd ..
```

## Instrucciones de Ejecución

### Entrenamiento y Notebook de evaluación
```bash
source venv/bin/activate
python src/entrenar.py
jupyter notebook notebooks/experimentacion_pln.ipynb
```

### Ejecución completa de la aplicación web
1. **Terminal 1 — Servidor Backend (puerto 8000):**
   ```bash
   source venv/bin/activate
   uvicorn web_vtuber.app:app --reload
   ```
2. **Terminal 2 — Interfaz Frontend (puerto 5173):**
   ```bash
   cd frontend
   npm run dev
   ```
3. Abrir **`http://localhost:5173`** en el navegador.

## Ejemplos de Conversaciones

### 1. Seguimiento contextual multi-turno (Efecto Fotoeléctrico)
* **Usuario:** `¿Qué es el efecto fotoeléctrico?`
  **Guía:** `[Zona 3: Electromagnetismo y Optica - Efecto Fotoelectrico y Fotones]` Es el fenómeno físico en el que una superficie metálica emite electrones cuando incide sobre ella radiación electromagnética (luz) con una frecuencia suficientemente alta.
* **Usuario:** `¿Cuál es su fórmula matemática?`
  **Guía:** `[Zona 3: Electromagnetismo y Optica - Efecto Fotoelectrico y Fotones]` La energía máxima del electrón emitido es: `E_c_max = h * f - Phi`, donde `h` es la constante de Planck, `f` la frecuencia de la luz y `Phi` la función de trabajo del material.
* **Usuario:** `¿Quién lo descubrió?`
  **Guía:** `[Zona 3: Electromagnetismo y Optica - Efecto Fotoelectrico y Fotones]` Heinrich Hertz lo observó en 1887, y Albert Einstein lo explicó en 1905 usando la hipótesis cuántica de Max Planck, trabajo por el cual recibió el Premio Nobel de Física en 1921.

### 2. Exploración guiada por zonas
* **Usuario:** `¿Qué zonas tiene el museo?`
  **Guía:** Lista las 4 zonas activas de la sala (Mecánica y Gravedad, Energía y Termodinámica, Electromagnetismo y Óptica, Mundo Cuántico).
* **Usuario:** `Mecánica y gravedad`
  **Guía:** `¡Bien! Te enseñaré sobre Mecánica y Gravedad. ¿Qué deseas preguntar?` y muestra los temas sugeridos de la Zona 1.

### 3. Control de dominio (Rechazo fuera de temática)
* **Usuario:** `¿Cómo se prepara un pastel de chocolate?`
  **Guía:** `Disculpa, mi conocimiento está limitado únicamente a la exhibición de Física. No puedo responder sobre temas externos a esta sala, pero con gusto te explico cualquier fenómeno físico.`