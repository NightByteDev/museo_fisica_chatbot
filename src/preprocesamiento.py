import re
import unicodedata


def limpiar_texto(texto: str) -> str:
    """
    Normaliza y limpia una cadena de texto en espanol para clasificacion de intenciones.
    Pasos:
    1. Conversion a minusculas.
    2. Eliminacion de acentos y diacriticos (ej. 'fisica' == 'física').
    3. Eliminacion de signos de puntuacion y caracteres especiales.
    4. Normalizacion de espacios en blanco.
    """
    if not isinstance(texto, str):
        return ""

    # 1. Minusculas y espacios extremos
    texto = texto.lower().strip()

    # 2. Normalizacion Unicode NFD para separar tildes y eliminarlas
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    # 3. Conservar unicamente letras (incluyendo n/ene) y espacios
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)

    # 4. Colapsar multiples espacios en uno solo
    texto = re.sub(r"\s+", " ", texto).strip()

    return texto