import random

# Variantes de respuesta para intenciones conversacionales (minimo 3 por intencion - Req. 3.5.B)
RESPUESTAS_GENERALES = {
    "saludo": [
        "Hola, bienvenido a la Sala de Fisica del museo. Soy tu guia virtual y puedo explicarte conceptos de mecanica, energia, electromagnetismo o fisica cuantica. ¿Por cual tema empezamos?",
        "Que tal, un gusto recibirte en la exhibicion de Fisica. Podemos explorar desde agujeros negros y relatividad hasta fenomenos cuanticos. ¿Que te da curiosidad hoy?",
        "Bienvenido a la galeria de Fisica. Estoy listo para responder tus dudas sobre leyes fisicas, formulas, experimentos e historia cientifica. ¿Sobre que fenomeno quieres preguntar?"
    ],
    "despedida": [
        "Ha sido un gusto acompanarte en este recorrido por la Sala de Fisica. Cuando quieras volver a explorar el universo, aqui estare. ¡Hasta pronto!",
        "Muchas gracias por visitar nuestra exhibicion de Fisica. Espero que las explicaciones hayan sido claras. ¡Que tengas excelente dia!",
        "Nos vemos pronto. Si te surgen mas dudas sobre energia, relatividad o cuantica en otra visita, aqui estare para ayudarte."
    ],
    "exploracion_sala": [
        "Nuestra Sala de Fisica se divide en 4 zonas:\n1. Mecanica y Gravedad (Leyes de Newton, agujeros negros, relatividad).\n2. Energia y Termodinamica (Energia cinetica, entropia, fusion nuclear).\n3. Electromagnetismo y Optica (Ondas electromagneticas, efecto fotoelectrico, campos magneticos).\n4. Mundo Cuantico (Superposicion, incertidumbre, gato de Schrodinger).\n¿Cual te gustaria explorar?",
        "En esta exhibicion puedes preguntarme definiciones, como funcionan los fenomenos, sus formulas matematicas, aplicaciones tecnologicas, datos historicos o comparaciones sobre temas como relatividad, entropia, fotones, gravedad y fisica cuantica.",
        "Puedes consultar cualquiera de nuestros 12 modulos activos: agujeros negros, leyes de Newton, relatividad, energia cinetica, entropia, fusion nuclear, efecto fotoelectrico, ondas electromagneticas, campo magnetico, superposicion cuantica, principio de incertidumbre o el gato de Schrodinger."
    ],
    "fuera_de_dominio": [
        "Esa consulta queda fuera de mi especialidad. Soy el guia exclusivo de la Sala de Fisica del museo, por lo que no manejo temas de otras areas. ¿Te gustaria preguntar sobre energia, gravedad, luz o fisica cuantica?",
        "Disculpa, mi conocimiento esta limitado unicamente a la exhibicion de Fisica. No puedo responder sobre temas externos a esta sala, pero con gusto te explico cualquier fenomeno fisico.",
        "Parece que esa pregunta pertenece a otra area fuera de la Sala de Fisica. Si quieres, podemos retomar temas como mecanica clasica, termodinamica, electromagnetismo o mecanica cuantica."
    ],
    "aclaracion_sin_tema": [
        "Me encantaria darte ese dato, pero no me has indicado sobre que fenomeno fisico hablamos. Por ejemplo, puedes preguntar por la energia cinetica, el efecto fotoelectrico o los agujeros negros.",
        "Para darte una respuesta precisa necesito saber a que concepto fisico te refieres. ¿Hablamos de relatividad, entropia, ondas electromagneticas o algun otro tema de la sala?",
        "No tengo un tema activo en nuestra conversacion actual. Dime primero que concepto o experimento de fisica te interesa y con gusto profundizamos en el."
    ]
}

# Mapa de palabras clave normalizadas (sin acentos) -> identificador de concepto
PALABRAS_CLAVE_TEMAS = {
    "agujero negro": "agujero_negro",
    "agujeros negros": "agujero_negro",
    "horizonte de sucesos": "agujero_negro",
    "singularidad": "agujero_negro",
    "newton": "leyes_newton",
    "inercia": "leyes_newton",
    "leyes del movimiento": "leyes_newton",
    "fuerza": "leyes_newton",
    "relatividad": "relatividad",
    "dilatacion del tiempo": "relatividad",
    "espacio tiempo": "relatividad",
    "gemelos": "relatividad",
    "energia cinetica": "energia_cinetica",
    "energia potencial": "energia_cinetica",
    "conservacion de la energia": "energia_cinetica",
    "trabajo mecanico": "energia_cinetica",
    "entropia": "entropia",
    "termodinamica": "entropia",
    "calor": "entropia",
    "equilibrio termico": "entropia",
    "fusion": "fusion_nuclear",
    "fision": "fusion_nuclear",
    "nuclear": "fusion_nuclear",
    "reactor": "fusion_nuclear",
    "fotoelectrico": "efecto_fotoelectrico",
    "foton": "efecto_fotoelectrico",
    "fotones": "efecto_fotoelectrico",
    "cuanto de energia": "efecto_fotoelectrico",
    "onda": "ondas_electromagneticas",
    "ondas": "ondas_electromagneticas",
    "luz": "ondas_electromagneticas",
    "espectro": "ondas_electromagneticas",
    "refraccion": "ondas_electromagneticas",
    "campo magnetico": "campo_magnetico",
    "magnetismo": "campo_magnetico",
    "induccion": "campo_magnetico",
    "electromagnetismo": "campo_magnetico",
    "superposicion": "superposicion_cuantica",
    "entrelazamiento": "superposicion_cuantica",
    "doble rendija": "superposicion_cuantica",
    "cuantica": "superposicion_cuantica",
    "incertidumbre": "principio_incertidumbre",
    "heisenberg": "principio_incertidumbre",
    "schrodinger": "gato_schrodinger",
    "gato": "gato_schrodinger",
    "gravedad": "agujero_negro",
    "estrella": "agujero_negro",
    "estrellas": "agujero_negro",
    "espacio": "relatividad",
    "tiempo": "relatividad",
    "velocidad de la luz": "relatividad",
    "movimiento": "leyes_newton",
    "aceleracion": "leyes_newton",
    "masa": "leyes_newton",
    "energia": "energia_cinetica",
    "velocidad": "energia_cinetica",
    "temperatura": "entropia",
    "atomo": "fusion_nuclear",
    "atomos": "fusion_nuclear",
    "electron": "efecto_fotoelectrico",
    "electrones": "efecto_fotoelectrico",
    "panel solar": "efecto_fotoelectrico",
    "colores": "ondas_electromagneticas",
    "wifi": "ondas_electromagneticas",
    "iman": "campo_magnetico",
    "imanes": "campo_magnetico",
    "electricidad": "campo_magnetico",
    "corriente": "campo_magnetico",
    "qubit": "superposicion_cuantica",
    "computacion cuantica": "superposicion_cuantica",
    "particula": "principio_incertidumbre",
    "particulas": "principio_incertidumbre",
    "mecanica": "mecanica_clasica",
    "mecanica clasica": "mecanica_clasica",
    "cinematica": "mecanica_clasica",
    "dinamica": "mecanica_clasica",
    "primera ley": "primera_ley_newton",
    "ley de la inercia": "primera_ley_newton",
    "segunda ley": "segunda_ley_newton",
    "ley fundamental de la dinamica": "segunda_ley_newton",
    "tercera ley": "tercera_ley_newton",
    "accion y reaccion": "tercera_ley_newton",
    "primer ley": "primera_ley_newton",
    "segunda ley": "segunda_ley_newton",
    "tercer ley": "tercera_ley_newton",
}

ZONAS_MUSEO = {
    "zona_1": {
        "zona": "Zona 1: Mecanica y Gravedad",
        "claves": ["mecanica y gravedad", "zona 1", "zona uno", "gravedad y mecanica"],
        "respuesta": (
            "¡Bien! Te enseñaré sobre Mecánica y Gravedad. ¿Qué deseas preguntar?\n\n"
            "Te puedo sugerir estos temas de esta zona:\n"
            "• ¿Qué es la mecánica clásica?\n"
            "• Dime las leyes de Newton (o pregunta por la primera, segunda o tercera ley)\n"
            "• ¿Qué es un agujero negro?\n"
            "• ¿Qué es la teoría de la relatividad?"
        ),
    },
    "zona_2": {
        "zona": "Zona 2: Energia y Termodinamica",
        "claves": ["energia y termodinamica", "zona 2", "zona dos", "termodinamica y energia"],
        "respuesta": (
            "¡Excelente elección! Exploraremos Energía y Termodinámica. ¿Qué te gustaría saber?\n\n"
            "Te puedo sugerir estos temas de esta zona:\n"
            "• ¿Qué es la energía cinética y la conservación de la energía?\n"
            "• ¿Qué significa la entropía?\n"
            "• ¿Qué diferencia hay entre fisión y fusión nuclear?"
        ),
    },
    "zona_3": {
        "zona": "Zona 3: Electromagnetismo y Optica",
        "claves": ["electromagnetismo y optica", "zona 3", "zona tres", "optica y electromagnetismo"],
        "respuesta": (
            "¡Perfecto! Entramos a Electromagnetismo y Óptica. ¿Qué deseas preguntar?\n\n"
            "Te puedo sugerir estos temas de esta zona:\n"
            "• ¿Qué es el efecto fotoeléctrico?\n"
            "• ¿Qué son las ondas electromagnéticas y la luz?\n"
            "• ¿Cómo funciona la inducción y el campo magnético?"
        ),
    },
    "zona_4": {
        "zona": "Zona 4: Mundo Cuantico",
        "claves": ["mundo cuantico", "zona 4", "zona cuatro", "fisica cuantica", "mecanica cuantica"],
        "respuesta": (
            "¡Bienvenido al Mundo Cuántico! Aquí las reglas cotidianas cambian por completo. ¿Qué deseas preguntar?\n\n"
            "Te puedo sugerir estos temas de esta zona:\n"
            "• ¿Qué es la superposición y el entrelazamiento cuántico?\n"
            "• ¿En qué consiste el principio de incertidumbre de Heisenberg?\n"
            "• Explícame el experimento del gato de Schrödinger"
        ),
    },
}

CONCEPTOS_FISICA = {
    "agujero_negro": {
        "nombre": "Agujeros Negros",
        "zona": "Zona 1: Mecanica y Gravedad",
        "definicion_concepto": "Un agujero negro es una region finita del espacio-tiempo con una concentracion de masa tan enorme que genera un campo gravitatorio del cual nada, ni siquiera la luz, puede escapar una vez cruzado su horizonte de sucesos.",
        "como_funciona": "Se forman principalmente cuando una estrella supermasiva agota su combustible nuclear y colapsa bajo su propia gravedad en una supernova, comprimiendo toda su materia en un volumen microscopico.",
        "formula_matematica": "El limite de no retorno se define mediante el Radio de Schwarzschild: R_s = (2 * G * M) / c^2, donde G es la constante gravitacional, M la masa del objeto y c la velocidad de la luz.",
        "aplicacion_tecnologica": "Estudiarlos permite poner a prueba la relatividad general en condiciones extremas y desarrollar algoritmos de interferometria astronomica (como el telescopio Event Horizon) que hoy se reutilizan en imagenologia medica.",
        "historia_cientifico": "Karl Schwarzschild hallo la primera solucion exacta en 1916 a partir de las ecuaciones de Albert Einstein, mientras que Stephen Hawking demostro en 1974 que emiten radiacion termica.",
        "comparacion_conceptos": "A diferencia de una estrella de neutrones, que sostiene su peso mediante presion cuantica de neutrones, en un agujero negro la gravedad vence cualquier fuerza conocida.",
        "experimento_curiosidad": "Dato curioso: si te acercaras a un agujero negro, un observador lejano veria que tu reloj avanza cada vez mas lento debido a la dilatacion gravitacional del tiempo.",
        "profundizar_ejemplo": "Imagina una cama elastica muy tensa: si pones una canica, se hunde un poco; pero si pones una bola de boliche pesadisima, la tela se hunde tanto que cualquier canica que pase cerca cae sin poder volver a subir."
    },
    "leyes_newton": {
        "nombre": "Leyes del Movimiento de Newton",
        "zona": "Zona 1: Mecanica y Gravedad",
        "definicion_concepto": "Las tres leyes de Newton son los principios fundamentales de la mecanica clasica: 1) Ley de la Inercia, 2) Ley Fundamental de la Dinamica (F = m * a) y 3) Ley de Accion y Reaccion.",
        "como_funciona": "1. Primera Ley (Inercia): Todo cuerpo permanece en reposo o movimiento rectilineo uniforme si no actua una fuerza neta.\n2. Segunda Ley (Dinamica): La aceleracion de un objeto es proporcional a la fuerza neta e inversamente proporcional a su masa.\n3. Tercera Ley (Accion y Reaccion): A toda fuerza de accion corresponde una reaccion de igual magnitud y sentido opuesto.",
        "formula_matematica": "Primera ley: Suma(F) = 0 -> v = constante | Segunda ley: F = m * a | Tercera ley: F_AB = -F_BA.",
        "aplicacion_tecnologica": "Son la base del diseno automotriz, los cinturones de seguridad, la aeronautica, la ingenieria civil y la propulsion de cohetes espaciales.",
        "historia_cientifico": "Fueron publicadas por Isaac Newton en 1687 en su obra 'Principia Mathematica', apoyandose en observaciones previas de Galileo Galilei.",
        "comparacion_conceptos": "Mientras la mecanica de Newton funciona con total precision a velocidades cotidianas, pierde exactitud cerca de la velocidad de la luz, donde entra la relatividad de Einstein.",
        "experimento_curiosidad": "En el espacio exterior, lejos de cualquier atmosfera o friccion, si lanzas una herramienta seguira viajando en linea recta indefinidamente gracias a la primera ley.",
        "profundizar_ejemplo": "Cuando vas en un autobus y frena de golpe, tu cuerpo tiende a seguir hacia adelante (1ra ley); mientras mas pesado sea el autobus, mas fuerza requiere frenarlo (2da ley)."
    },
    "primera_ley_newton": {
        "nombre": "Primera Ley de Newton (Inercia)",
        "zona": "Zona 1: Mecanica y Gravedad",
        "definicion_concepto": "La Primera Ley de Newton o Ley de la Inercia establece que todo cuerpo persevera en su estado de reposo o de movimiento rectilineo uniforme a no ser que sea obligado a cambiar su estado por fuerzas netas impresas sobre el.",
        "como_funciona": "Un objeto no puede cambiar su velocidad ni su direccion por si solo; necesita una fuerza externa desbalanceada (como friccion, gravedad o un empuje) para acelerar o detenerse.",
        "formula_matematica": "Matematicamente se expresa como condicion de equilibrio: si Suma(F) = 0, entonces a = 0 y la velocidad v permanece constante.",
        "aplicacion_tecnologica": "Explica por que los automoviles necesitan cinturones de seguridad y cabeceras: ante un choque o frenado brusco, el cuerpo del pasajero tiende a conservar la velocidad que llevaba.",
        "historia_cientifico": "Fue formulada por Isaac Newton en 1687 a partir del principio de inercia descubierto previamente por Galileo Galilei.",
        "comparacion_conceptos": "A diferencia de la segunda ley que mide cuanto acelera un cuerpo cuando hay fuerza neta, la primera ley describe que ocurre cuando las fuerzas estan equilibradas.",
        "experimento_curiosidad": "La sonda Voyager 1 sigue viajando fuera del sistema solar a mas de 60,000 km/h sin tener motores encendidos, impulsada unicamente por su propia inercia.",
        "profundizar_ejemplo": "Si jalas rapidamente un mantel debajo de platos pesados sobre una mesa lisa, los platos casi no se mueven porque su inercia los mantiene en reposo."
    },
    "segunda_ley_newton": {
        "nombre": "Segunda Ley de Newton (Dinamica)",
        "zona": "Zona 1: Mecanica y Gravedad",
        "definicion_concepto": "La Segunda Ley de Newton establece que la aceleracion que adquiere un cuerpo es directamente proporcional a la fuerza neta que actua sobre el e inversamente proporcional a su masa.",
        "como_funciona": "Si aplicas la misma fuerza a dos objetos de distinta masa, el mas ligero acelerara mucho mas rapido que el mas pesado.",
        "formula_matematica": "Su ecuacion fundamental es: F = m * a (Fuerza neta en Newtons = masa en kilogramos por aceleracion en m/s^2).",
        "aplicacion_tecnologica": "Se utiliza para calcular la potencia necesaria en motores de aviones, trenes de carga, gruas industriales y lanzamientos orbitales.",
        "historia_cientifico": "Fue enunciada por Isaac Newton en 1687 relacionando el cambio de cantidad de movimiento con la fuerza aplicada.",
        "comparacion_conceptos": "Mientras la primera ley trata del equilibrio (fuerza neta cero), la segunda cuantifica exactamente el cambio de movimiento cuando existe una fuerza neta.",
        "experimento_curiosidad": "Un Newton (1 N) equivale exactamente a la fuerza necesaria para acelerar una masa de 1 kilogramo a razon de 1 metro por segundo al cuadrado.",
        "profundizar_ejemplo": "Empujar un carrito de supermercado vacio requiere poca fuerza para acelerarlo, pero cuando esta lleno necesitas aplicar mucha mas fuerza para lograr la misma aceleracion."
    },
    "tercera_ley_newton": {
        "nombre": "Tercera Ley de Newton (Accion y Reaccion)",
        "zona": "Zona 1: Mecanica y Gravedad",
        "definicion_concepto": "La Tercera Ley de Newton establece que siempre que un objeto ejerce una fuerza sobre un segundo objeto, este segundo objeto ejerce una fuerza de igual magnitud y direccion opuesta sobre el primero.",
        "como_funciona": "Las fuerzas en la naturaleza siempre aparecen en pares simultaneos (accion y reaccion) actuando sobre cuerpos distintos, por lo que nunca se cancelan entre si.",
        "formula_matematica": "Se expresa vectorialmente como: F_12 = -F_21 (la fuerza del cuerpo 1 sobre el 2 es igual y opuesta a la del 2 sobre el 1).",
        "aplicacion_tecnologica": "Es el principio de propulsion de todos los cohetes espaciales, motores a reaccion de aviones, helices de barcos y drones.",
        "historia_cientifico": "Fue formulada por Isaac Newton en 1687 completando las tres leyes del movimiento clasico.",
        "comparacion_conceptos": "Aunque las fuerzas de accion y reaccion tienen la misma intensidad, producen aceleraciones distintas si los dos cuerpos tienen masas diferentes.",
        "experimento_curiosidad": "Un cohete funciona en el vacio del espacio precisamente gracias a esta ley: expulsa gases hacia atras (accion) y los gases empujan al cohete hacia adelante (reaccion).",
        "profundizar_ejemplo": "Cuando saltas desde una patineta hacia adelante, tus pies empujan la patineta hacia atras con la misma fuerza con la que ella te impulsa."
    },

    "relatividad": {
        "nombre": "Teoria de la Relatividad",
        "zona": "Zona 1: Mecanica y Gravedad",
        "definicion_concepto": "Es el marco fisico formulado por Albert Einstein que establece que el espacio y el tiempo no son absolutos, sino que forman un tejido unificado que depende del movimiento del observador y de la gravedad.",
        "como_funciona": "En la relatividad especial, la velocidad de la luz es constante para todos, lo que provoca que el tiempo transcurra mas lento y las longitudes se contraigan al viajar muy rapido. En la general, la masa curva el espacio-tiempo.",
        "formula_matematica": "La equivalencia masa-energia se expresa con E = m * c^2, y la dilatacion temporal con t' = t / sqrt(1 - v^2 / c^2).",
        "aplicacion_tecnologica": "Sin las correcciones relativistas en los relojes atomicos de los satelites, los sistemas GPS acumularian un error de ubicacion de unos 10 kilometros cada dia.",
        "historia_cientifico": "Albert Einstein publico la Relatividad Especial en 1905 y la Relatividad General en 1915, confirmada en 1919 durante un eclipse solar observado por Arthur Eddington.",
        "comparacion_conceptos": "La relatividad especial analiza sistemas sin gravedad a velocidades constantes, mientras que la relatividad general incorpora la aceleracion y explica la gravedad como geometria.",
        "experimento_curiosidad": "En la famosa paradoja de los gemelos, si uno viaja en una nave al 90% de la velocidad de la luz y regresa a la Tierra, habra envejecido menos que su hermano que se quedo en casa.",
        "profundizar_ejemplo": "Piensa en el espacio-tiempo como un trampolin: una bola pesada en el centro curva la superficie, y una canica que rueda cerca gira alrededor no por una cuerda invisible, sino porque sigue la curva del terreno."
    },
    "energia_cinetica": {
        "nombre": "Energia Cinetica y Conservacion de la Energia",
        "zona": "Zona 2: Energia y Termodinamica",
        "definicion_concepto": "La energia cinetica es la energia que posee un cuerpo debido a su movimiento, mientras que el principio de conservacion establece que la energia total de un sistema aislado no se crea ni se destruye, solo se transforma.",
        "como_funciona": "Para acelerar un objeto desde el reposo se requiere aplicar un trabajo mecanico; ese trabajo queda almacenado en el cuerpo como energia cinetica y se libera al frenar o impactar.",
        "formula_matematica": "La energia cinetica se calcula con: E_c = (1/2) * m * v^2, donde m es la masa en kilogramos y v la velocidad en metros por segundo.",
        "aplicacion_tecnologica": "Se aprovecha en las turbinas hidroelectricas, los aerogeneradores eolicos y los sistemas de frenado regenerativo de los autos electricos que recargan su bateria al desacelerar.",
        "historia_cientifico": "Gottfried Leibniz introdujo la nocion matematica inicial ('vis viva'), y mas tarde James Prescott Joule y Hermann von Helmholtz consolidaron la conservacion de la energia en el siglo XIX.",
        "comparacion_conceptos": "La energia potencial depende de la posicion o altura de un objeto, mientras que la energia cinetica depende exclusivamente de su masa y rapidez de movimiento.",
        "experimento_curiosidad": "Como la velocidad esta elevada al cuadrado en la formula, duplicar la velocidad de un automovil cuadruplica su energia cinetica y su distancia de frenado.",
        "profundizar_ejemplo": "En una montana rusa, al llegar a la cima tienes maxima energia potencial; al caer por la bajada, esa altura se transforma por completo en velocidad (energia cinetica)."
    },
    "entropia": {
        "nombre": "Entropia y Termodinamica",
        "zona": "Zona 2: Energia y Termodinamica",
        "definicion_concepto": "La entropia es una magnitud termodinamica que mide el grado de desorden molecular de un sistema o la cantidad de energia termica que ya no puede aprovecharse para realizar trabajo util.",
        "como_funciona": "Segun la segunda ley de la termodinamica, en cualquier proceso natural aislado la entropia tiende a aumentar, haciendo que el calor fluya espontaneamente de los cuerpos calientes a los frios.",
        "formula_matematica": "En termodinamica clasica, el cambio de entropia se define como: Delta_S = Q_rev / T (calor transferido reversiblemente dividido entre la temperatura absoluta en Kelvin).",
        "aplicacion_tecnologica": "Determina la eficiencia maxima de los motores de combustion, plantas termoelectricas, refrigeradores y sistemas de enfriamiento en centros de datos.",
        "historia_cientifico": "Rudolf Clausius acuno el termino entropia en 1865, y Ludwig Boltzmann le dio su interpretacion estadistica microscopica relacionandola con los microestados posibles.",
        "comparacion_conceptos": "El calor es energia en transito por diferencia termica, la temperatura mide la agitacion promedio de las moleculas, y la entropia mide como se dispersa esa energia.",
        "experimento_curiosidad": "La entropia es la unica ley de la fisica que marca una 'flecha del tiempo': explica por que un huevo roto nunca vuelve a armarse solo.",
        "profundizar_ejemplo": "Si abres un frasco de perfume en una esquina de tu cuarto, las moleculas se dispersan por toda la habitacion (mayor entropia) y nunca regresan por si solas dentro del frasco."
    },
    "fusion_nuclear": {
        "nombre": "Fusion y Fision Nuclear",
        "zona": "Zona 2: Energia y Termodinamica",
        "definicion_concepto": "La fusion nuclear es la union de dos nucleos atomicos ligeros para formar uno mas pesado liberando enormes cantidades de energia; la fision es el proceso inverso de dividir un nucleo pesado.",
        "como_funciona": "Al fusionar isotopos de hidrogeno a temperaturas de millones de grados, una pequena fraccion de la masa total se convierte directamente en energia segun la ecuacion de Einstein.",
        "formula_matematica": "La energia liberada por defecto de masa sigue la relacion: Delta_E = Delta_m * c^2.",
        "aplicacion_tecnologica": "La fision alimenta las centrales nucleares actuales y la medicina nuclear; la fusion es la fuente de energia del Sol y se investiga en reactores experimentales como ITER para generar energia limpia.",
        "historia_cientifico": "Lise Meitner y Otto Hahn explicaron la fision nuclear en 1938, mientras que Hans Bethe descifro en 1939 las reacciones de fusion que mantienen encendidas a las estrellas.",
        "comparacion_conceptos": "La fusion produce mucha mas energia por kilogramo que la fision y no genera residuos radiactivos de larga duracion, aunque exige temperaturas extremas para iniciarse.",
        "experimento_curiosidad": "En el nucleo del Sol se fusionan alrededor de 600 millones de toneladas de hidrogeno cada segundo para producir la luz y el calor que llegan a la Tierra.",
        "profundizar_ejemplo": "Piensa en la fision como romper una gota grande de agua en dos pequenas, y en la fusion como juntar dos gotas pequenas para formar una mayor liberando un destello de energia."
    },
    "efecto_fotoelectrico": {
        "nombre": "Efecto Fotoelectrico y Fotones",
        "zona": "Zona 3: Electromagnetismo y Optica",
        "definicion_concepto": "Es el fenomeno fisico en el que una superficie metalica emite electrones cuando incide sobre ella radiacion electromagnetica (luz) con una frecuencia suficientemente alta.",
        "como_funciona": "La luz viaja en paquetes discretos de energia llamados fotones. Si un foton tiene energia suficiente para vencer la funcion de trabajo del metal, arranca un electron instantaneamente.",
        "formula_matematica": "La energia maxima del electron emitido es: E_c_max = h * f - Phi, donde h es la constante de Planck, f la frecuencia de la luz y Phi la funcion de trabajo del material.",
        "aplicacion_tecnologica": "Es el principio fundamental de los paneles solares fotovoltaicos, los sensores de las camaras digitales, las celdas fotoelectricas de alumbrado publico y los lectores opticos.",
        "historia_cientifico": "Heinrich Hertz lo observo en 1887, y Albert Einstein lo explico en 1905 usando la hipotesis cuantica de Max Planck, trabajo por el cual recibio el Premio Nobel de Fisica en 1921.",
        "comparacion_conceptos": "A diferencia de la teoria ondulatoria clasica que predecia que aumentar el brillo arrancaria electrones, el efecto fotoelectrico demostro que lo decisivo es la frecuencia (color) de la luz.",
        "experimento_curiosidad": "Una luz roja muy intensa puede no arrancar ni un solo electron de ciertos metales, mientras que una luz ultravioleta muy debil los expulsa de inmediato.",
        "profundizar_ejemplo": "Imagina los fotones como pelotas lanzadas contra una ventana: si lanzas muchas pelotas de esponja (luz roja), el vidrio no se rompe; pero una sola bola de acero (luz ultravioleta) si lo logra."
    },
    "ondas_electromagneticas": {
        "nombre": "Ondas Electromagneticas y Luz",
        "zona": "Zona 3: Electromagnetismo y Optica",
        "definicion_concepto": "Son perturbaciones formadas por campos electricos y magneticos oscilantes perpendiculares entre si que transportan energia a traves del espacio sin necesitar un medio material.",
        "como_funciona": "Una carga electrica acelerada genera un campo electrico variable que induce un campo magnetico variable, retroalimentandose mutuamente y viajando en el vacio a la velocidad de la luz.",
        "formula_matematica": "La velocidad de propagacion en el vacio cumple: c = lambda * f (longitud de onda por frecuencia), equivalente a aproximadamente 300,000 km/s.",
        "aplicacion_tecnologica": "Sustentan las comunicaciones Wi-Fi, redes celulares 5G, transmisiones de radio, hornos de microondas, rayos X medicos y fibra optica.",
        "historia_cientifico": "James Clerk Maxwell predijo su existencia teoricamente en 1865 mediante sus cuatro ecuaciones, y Heinrich Hertz las genero y detecto en laboratorio en 1887.",
        "comparacion_conceptos": "A diferencia del sonido (onda mecanica que requiere aire o agua para viajar), las ondas electromagneticas se propagan perfectamente en el vacio del espacio exterior.",
        "experimento_curiosidad": "La luz visible que perciben nuestros ojos representa menos del 0.0035% de todo el espectro electromagnetico conocido.",
        "profundizar_ejemplo": "Cuando sintonizas una estacion de radio o conectas tu celular al Wi-Fi, tu dispositivo esta captando 'colores' de luz invisibles para el ojo humano."
    },
    "campo_magnetico": {
        "nombre": "Campo Magnetico e Induccion Electromagnetica",
        "zona": "Zona 3: Electromagnetismo y Optica",
        "definicion_concepto": "El campo magnetico es la region del espacio donde se manifiestan fuerzas magneticas sobre cargas en movimiento o materiales ferromagneticos; la induccion es la generacion de corriente electrica mediante un campo magnetico variable.",
        "como_funciona": "Mover un iman cerca de una bobina conductora altera el flujo magnetico a traves de ella, induciendo una fuerza electromotriz que impulsa electrones formando una corriente electrica.",
        "formula_matematica": "La Ley de Faraday de la induccion se escribe: FEM = - d(Phi_B) / dt (el voltaje inducido es proporcional a la rapidez con que cambia el flujo magnetico).",
        "aplicacion_tecnologica": "Es la base de los generadores electricos de todas las centrales energeticas, los motores electricos, los transformadores, las tarjetas de induccion y las resonancias magneticas.",
        "historia_cientifico": "Hans Christian Oersted descubrio en 1820 que una corriente desvia una brujula, y Michael Faraday descubrio el fenomeno inverso de induccion electromagnetica en 1831.",
        "comparacion_conceptos": "Mientras el campo electrico actua sobre cargas tanto en reposo como en movimiento, el campo magnetico solo ejerce fuerza sobre cargas electricas que estan moviendose.",
        "experimento_curiosidad": "El campo magnetico de la Tierra actua como un escudo invisible que desvia el viento solar y produce las auroras boreales cerca de los polos.",
        "profundizar_ejemplo": "Cuando pedaleas una bicicleta con dinamo para encender su faro, estas girando un iman frente a un cable de cobre para convertir movimiento en electricidad."
    },
    "superposicion_cuantica": {
        "nombre": "Superposicion y Entrelazamiento Cuantico",
        "zona": "Zona 4: Mundo Cuantico",
        "definicion_concepto": "La superposicion cuantica es la capacidad de un sistema subatomico de existir en una combinacion lineal de multiples estados simultaneamente hasta que se realiza una medicion.",
        "como_funciona": "La evolucion del sistema se describe mediante una funcion de onda probabilistica. Al interactuar con un detector (medicion), la funcion colapsa hacia un unico resultado definido.",
        "formula_matematica": "Un estado qubit en superposicion se representa como: |psi> = alpha|0> + beta|1>, donde |alpha|^2 + |beta|^2 = 1.",
        "aplicacion_tecnologica": "Es el fundamento de la computacion cuantica (qubits), la criptografia cuantica ultrasegura y los relojes atomicos de altisima precision.",
        "historia_cientifico": "Fue formalizada en la decada de 1920 por Erwin Schrodinger, Werner Heisenberg y Paul Dirac dentro de la interpretacion de Copenhague junto a Niels Bohr.",
        "comparacion_conceptos": "Un bit clasico solo puede valer 0 o 1 en un instante dado, mientras que un qubit en superposicion combina ambos estados para procesar informacion en paralelo.",
        "experimento_curiosidad": "En el experimento de la doble rendija, un solo electron disparado contra dos ranuras parece atravesar ambas a la vez generando un patron de interferencia.",
        "profundizar_ejemplo": "Imagina una moneda girando sobre una mesa: mientras gira no es ni cara ni cruz, sino una combinacion de ambas; solo cuando la detienes con la mano (medicion) se define un lado."
    },
    "principio_incertidumbre": {
        "nombre": "Principio de Incertidumbre de Heisenberg",
        "zona": "Zona 4: Mundo Cuantico",
        "definicion_concepto": "Establece que existe un limite fundamental en la naturaleza que impide conocer con precision arbitraria y simultanea ciertos pares de magnitudes fisicas de una particula, como su posicion y su momento lineal.",
        "como_funciona": "No se debe a un defecto de nuestros instrumentos de laboratorio, sino a la naturaleza dual onda-particula de la materia: confinar una onda en un punto exacto dispersa su longitud de onda y por tanto su velocidad.",
        "formula_matematica": "La desigualdad fundamental es: Delta_x * Delta_p >= h_barra / 2, donde Delta_x es la indeterminacion en posicion y Delta_p en momento.",
        "aplicacion_tecnologica": "Explica la estabilidad de los atomos (por que los electrones no caen sobre el nucleo) y permite el funcionamiento del microscopio de efecto tunel y las memorias flash.",
        "historia_cientifico": "Fue formulado por el fisico aleman Werner Heisenberg en 1927 en Copenhague.",
        "comparacion_conceptos": "En la fisica clasica, si conoces posicion y velocidad iniciales puedes predecir el futuro exacto de un proyectil; en la cuantica solo puedes calcular probabilidades.",
        "experimento_curiosidad": "Gracias a este principio, el vacio cuantico nunca esta completamente quieto: fluctua constantemente creando pares virtuales de particulas por fracciones infimas de segundo.",
        "profundizar_ejemplo": "Si tomas una foto con flash muy rapido a un auto veloz, ves exactamente donde esta (posicion precisa) pero no sabes que tan rapido iba; si la tomas borrosa, ves su velocidad pero no su punto exacto."
    },
    "gato_schrodinger": {
        "nombre": "Experimento Mental del Gato de Schrodinger",
        "zona": "Zona 4: Mundo Cuantico",
        "definicion_concepto": "Es una paradoja o experimento mental que ilustra lo extrano de trasladar las reglas de la superposicion cuantica desde el mundo microscopico de los atomos hacia objetos macroscopicos.",
        "como_funciona": "Se imagina una caja cerrada con un atomo radiactivo que tiene 50% de probabilidad de decaer en una hora; si decae, activa un mecanismo que libera veneno. Segun las reglas cuanticas, antes de abrir la caja el sistema estaria en superposicion.",
        "formula_matematica": "El estado combinado se modela como: |Psi> = (1 / sqrt(2)) * (|atomo_intacto, vivo> + |atomo_decaido, muerto>).",
        "aplicacion_tecnologica": "Aunque es un experimento teorico, impulso la investigacion sobre la decoherencia cuantica, clave para evitar errores en los procesadores cuanticos actuales.",
        "historia_cientifico": "Fue propuesto por el fisico austriaco Erwin Schrodinger en 1935 durante sus debates epistolares con Albert Einstein sobre la interpretacion de la mecanica cuantica.",
        "comparacion_conceptos": "Schrodinger no propuso el experimento para decir que un gato real este vivo y muerto a la vez, sino para criticar lo incompleta que parecia la interpretacion estandar de su epoca.",
        "experimento_curiosidad": "En la practica, la decoherencia ambiental (choques con moleculas de aire y fotones termicos) destruye la superposicion en objetos grandes en menos de una billonesima de segundo.",
        "profundizar_ejemplo": "Es como recibir un sobre cerrado con la calificacion de un examen: antes de abrirlo vives con la incertidumbre de ambos escenarios, y al abrirlo la realidad se concreta en uno solo."
    },

    "mecanica_clasica": {
        "nombre": "Mecanica Clasica",
        "zona": "Zona 1: Mecanica y Gravedad",
        "definicion_concepto": "La mecanica clasica es la rama de la fisica que estudia el movimiento de los cuerpos macroscopicos y las fuerzas que lo producen a velocidades mucho menores que la velocidad de la luz.",
        "como_funciona": "Se divide en cinematica (describe como se mueven los objetos mediante posicion, velocidad y aceleracion) y dinamica (analiza las causas del movimiento mediante las leyes de Newton y la conservacion de la energia).",
        "formula_matematica": "Sus ecuaciones base incluyen el movimiento rectilineo acelerado: x = x_0 + v_0*t + (1/2)*a*t^2 y la segunda ley de Newton: F = m * a.",
        "aplicacion_tecnologica": "Permite disenar puentes, edificios, vehiculos, turbinas, brazos roboticos y calcular las orbitas de satelites y sondas espaciales.",
        "historia_cientifico": "Fue cimentada por Galileo Galilei en el siglo XVII y unificada matematicamente por Isaac Newton en 1687.",
        "comparacion_conceptos": "A diferencia de la mecanica cuantica (que rige atomos y particulas subatomicas), la mecanica clasica es determinista: si conoces estado y fuerzas iniciales, predices la trayectoria exacta.",
        "experimento_curiosidad": "Con las ecuaciones de la mecanica clasica de hace mas de 300 anos fue posible calcular la trayectoria exacta para llevar el Apolo 11 a la Luna.",
        "profundizar_ejemplo": "Cuando lanzas un balon de basquetbol hacia el aro, la curva parabolica que describe en el aire se calcula por completo con mecanica clasica."
    },

}


def obtener_variante(clave: str) -> str:
    return random.choice(RESPUESTAS_GENERALES[clave])