import joblib
import numpy as np

from base_conocimiento import (
    CONCEPTOS_FISICA,
    PALABRAS_CLAVE_TEMAS,
    ZONAS_MUSEO,
    obtener_variante,
)
from preprocesamiento import limpiar_texto


class GestorDialogoMuseo:
    """
    Gestor conversacional con memoria de estado para la Sala de Fisica.
    Cumple con el flujo de 7 pasos y manejo de contexto de 3+ turnos (Seccion 3.5).
    """

    UMBRAL_CONFIANZA = 0.16

    INTENCIONES_CONTENIDO = {
        "definicion_concepto",
        "como_funciona",
        "formula_matematica",
        "aplicacion_tecnologica",
        "historia_cientifico",
        "comparacion_conceptos",
        "experimento_curiosidad",
        "profundizar_ejemplo",
    }

    PALABRAS_REFERENCIA = {
        "su", "sus", "eso", "esa", "ese", "esto", "esta", "este",
        "mismo", "misma", "anterior", "ahi", "respecto"
    }

    PALABRAS_FORMULA = {
        "formula", "ecuacion", "calcula", "calcular", "expresion",
        "matematicamente", "matematica", "variables", "simbolo"
    }

    PALABRAS_EXPLORACION = {
        "recomiendas", "recomienda", "sugieres", "sugiere", "sugerencia",
        "zonas", "zona", "temas", "tema", "modulos", "modulo",
        "pregunte", "pergunte", "preguntar", "opciones", "catalogo"
    }

    PREFIJOS_DEFINICION = (
        "que es ", "que son ", "define ", "definicion ",
        "significa ", "que significa ", "concepto de "
    )

    def __init__(
        self,
        ruta_modelo: str = "models/modelo_intenciones.joblib",
        ruta_vectorizador: str = "models/vectorizador_tfidf.joblib",
    ):
        self.modelo = joblib.load(ruta_modelo)
        self.vectorizador = joblib.load(ruta_vectorizador)
        self.reiniciar_conversacion()

    def reiniciar_conversacion(self) -> dict:
        """Elimina el contexto anterior e inicia una sesion limpia (Req. 3.5.E)."""
        self.tema_actual = None
        self.zona_actual = "Recepcion de Sala"
        self.ultima_intencion = None
        self.historial = []
        return {
            "respuesta": "Conversacion reiniciada. Bienvenido nuevamente a la Sala de Fisica, ¿que concepto te gustaria explorar?",
            "intencion": "reinicio",
            "confianza": 1.0,
            "tema_actual": None,
            "zona": self.zona_actual,
            "turno": 0,
        }

    def _detectar_zona_en_texto(self, texto_limpio: str):
        """Detecta si el visitante selecciono una de las 4 zonas tematicas."""
        for zona_id, datos in ZONAS_MUSEO.items():
            for clave in datos["claves"]:
                if clave in texto_limpio:
                    return zona_id
        return None

    def _detectar_tema_en_texto(self, texto_limpio: str):
        """Busca si el mensaje menciona alguno de los conceptos de la exhibicion."""
        for clave in sorted(PALABRAS_CLAVE_TEMAS.keys(), key=len, reverse=True):
            if clave in texto_limpio:
                return PALABRAS_CLAVE_TEMAS[clave]
        return None

    def procesar_mensaje(self, mensaje_usuario: str) -> dict:
        if not mensaje_usuario or not mensaje_usuario.strip():
            return {
                "respuesta": "Por favor escribe una pregunta sobre algun tema de la Sala de Fisica.",
                "intencion": "vacio",
                "confianza": 0.0,
                "tema_actual": self.tema_actual,
                "zona": self.zona_actual,
                "turno": len(self.historial),
            }

        texto_limpio = limpiar_texto(mensaje_usuario)
        vector = self.vectorizador.transform([texto_limpio])

        probabilidades = self.modelo.predict_proba(vector)[0]
        idx_max = int(np.argmax(probabilidades))
        intencion = str(self.modelo.classes_[idx_max])
        confianza = float(probabilidades[idx_max])

        # 1. Prioridad maxima: seleccion directa de una zona tematica
        zona_detectada = self._detectar_zona_en_texto(texto_limpio)
        if zona_detectada:
            info_zona = ZONAS_MUSEO[zona_detectada]
            self.zona_actual = info_zona["zona"]
            self.tema_actual = None
            self.ultima_intencion = "seleccion_zona"
            self.historial.append(
                {
                    "turno": len(self.historial) + 1,
                    "usuario": mensaje_usuario,
                    "intencion": "exploracion_sala",
                    "confianza": round(max(confianza, 0.85), 3),
                    "tema_activo": None,
                    "bot": info_zona["respuesta"],
                }
            )
            return {
                "respuesta": info_zona["respuesta"],
                "intencion": "exploracion_sala",
                "confianza": round(max(confianza, 0.85), 3),
                "tema_actual": "Explorando zona",
                "zona": self.zona_actual,
                "turno": len(self.historial),
            }

        # 2. Detectar concepto fisico especifico en la consulta
        tema_detectado = self._detectar_tema_en_texto(texto_limpio)
        if tema_detectado:
            self.tema_actual = tema_detectado
            self.zona_actual = CONCEPTOS_FISICA[tema_detectado]["zona"]

        # 3. Seleccionar respuesta coherente con contexto
        respuesta = self._seleccionar_respuesta(
            intencion, confianza, tema_detectado, texto_limpio
        )

        self.ultima_intencion = intencion
        self.historial.append(
            {
                "turno": len(self.historial) + 1,
                "usuario": mensaje_usuario,
                "intencion": intencion,
                "confianza": round(confianza, 3),
                "tema_activo": self.tema_actual,
                "bot": respuesta,
            }
        )

        info_tema = CONCEPTOS_FISICA.get(self.tema_actual, {})
        return {
            "respuesta": respuesta,
            "intencion": intencion,
            "confianza": round(confianza, 3),
            "tema_actual": info_tema.get("nombre", "General"),
            "zona": info_tema.get("zona", self.zona_actual),
            "turno": len(self.historial),
        }

    def _seleccionar_respuesta(
        self, intencion: str, confianza: float, tema_detectado, texto_limpio: str
    ) -> str:
        palabras = set(texto_limpio.split())
        tiene_pronombre_ref = bool(palabras & self.PALABRAS_REFERENCIA)
        pide_formula_explicita = bool(palabras & self.PALABRAS_FORMULA)
        pide_exploracion = bool(palabras & self.PALABRAS_EXPLORACION)

        # Evitar ecuaciones si el usuario pregunto "¿Cual es la primera ley...?" sin pedir formula
        if intencion == "formula_matematica" and not pide_formula_explicita:
            intencion = "definicion_concepto"

        # 1. Preguntas de recomendacion, temas o zonas disponibles
        if tema_detectado is None and (
            pide_exploracion
            or (intencion == "exploracion_sala" and confianza >= 0.10)
        ):
            return obtener_variante("exploracion_sala")

        # 2. Saludos y despedidas
        if intencion in {"saludo", "despedida"} and confianza >= 0.10:
            return obtener_variante(intencion)

        # 3. Fuera de dominio explicito sin tema fisico
        if intencion == "fuera_de_dominio" and tema_detectado is None:
            return obtener_variante("fuera_de_dominio")

        # 4. Tema fisico detectado explicitamente
        if tema_detectado is not None:
            if intencion not in self.INTENCIONES_CONTENIDO or confianza < 0.30:
                if texto_limpio.startswith(("dime las", "cuales son las", "explica las")):
                    intencion = "como_funciona"
                else:
                    intencion = "definicion_concepto"

            datos_tema = CONCEPTOS_FISICA[self.tema_actual]
            encabezado = f"[{datos_tema['zona']} - {datos_tema['nombre']}]\n"
            return encabezado + datos_tema[intencion]

        # 5. Pidio definir un concepto que no existe en la base de conocimiento
        es_definicion_nueva = (
            texto_limpio.startswith(self.PREFIJOS_DEFINICION)
            and tema_detectado is None
            and not tiene_pronombre_ref
        )
        if es_definicion_nueva:
            return (
                "No tengo una ficha especifica sobre ese termino en esta exhibicion. "
                "Puedes preguntarme por mecanica clasica, leyes de Newton, gravedad, "
                "energia cinetica, entropia, fusion nuclear, efecto fotoelectrico, luz o fisica cuantica."
            )

        # 6. Seguimiento sobre el tema activo en memoria
        es_seguimiento = (
            intencion == "profundizar_ejemplo"
            or len(palabras) <= 4
            or tiene_pronombre_ref
        )
        if intencion in self.INTENCIONES_CONTENIDO and es_seguimiento and confianza >= self.UMBRAL_CONFIANZA:
            if self.tema_actual is None:
                return obtener_variante("aclaracion_sin_tema")
            datos_tema = CONCEPTOS_FISICA[self.tema_actual]
            encabezado = f"[{datos_tema['zona']} - {datos_tema['nombre']}]\n"
            return encabezado + datos_tema[intencion]

        return obtener_variante("fuera_de_dominio")