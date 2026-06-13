# ============================================================
#  SISTEMA DE VALIDACIÓN TCP/IP
#  Máquina de Estado Finita (MEF) — Modelo de Moore
#  Proyecto Matemáticas Discretas II – Univalle 2026
#
#  M = (S, I, O, f, g, s0)
#
#  S  = Conjunto de estados
#  I  = Alfabeto de entradas
#  O  = Conjunto de salidas
#  f  = Función de transición   f: S × I → S
#  g  = Función de salida       g: S × I → O
#  s0 = Estado inicial
#
#  ESTRUCTURA DE LA TRAMA (32 bits):
#  Pos: 0──────13 | 14─17 | 18──────31
#                   ↑ campo de control (4 bits)
#
#  CONDICIONES DE ACEPTACIÓN DE UNA TRAMA:
#  C1: Los 4 bits de control representan un número par (múltiplo de 2)
#  C2: Los 4 bits de control coinciden con el valor en la lista del receptor
# ============================================================


# ══════════════════════════════════════════════════════════════
#  CLASE ESTADO
# ══════════════════════════════════════════════════════════════
class Estado:
    def __init__(self, nombre: str, descripcion: str = ""):
        self.nombre = nombre
        self.descripcion = descripcion

    def __repr__(self):
        return f"Estado({self.nombre})"

    def __eq__(self, other):
        return isinstance(other, Estado) and self.nombre == other.nombre

    def __hash__(self):
        return hash(self.nombre)


# ══════════════════════════════════════════════════════════════
#  CLASE MÁQUINA DE ESTADO FINITA
# ══════════════════════════════════════════════════════════════
class MEF:
    """
    Implementa una Máquina de Estado Finita de Moore.
    La función de transición f y la función de salida g
    se representan como diccionarios (tablas), sin condicionales.
    """

    def __init__(self, S, I, O, f, g, s0):
        self.S  = S                          # Conjunto de estados
        self.I  = I                          # Alfabeto de entradas
        self.O  = O                          # Conjunto de salidas
        self.f  = f                          # Tabla de transición
        self.g  = g                          # Tabla de salidas
        self.s0 = s0                         # Estado inicial
        self.estado_actual = s0
        self.historial_estados = [s0.nombre]
        self.historial_salidas = []
        # Índice de estados por nombre para búsqueda O(1)
        self._idx_estados = {e.nombre: e for e in S}

    def resetear(self):
        """Vuelve la máquina al estado inicial."""
        self.estado_actual    = self.s0
        self.historial_estados = [self.s0.nombre]
        self.historial_salidas = []

    def procesar(self, entrada: str) -> str:
        """
        Procesa una entrada:
          1. Consulta g para obtener la salida
          2. Consulta f para obtener el nuevo estado
          3. Actualiza el estado actual
        Todo mediante diccionarios — sin if/elif.
        """
        clave  = (self.estado_actual.nombre, entrada)
        salida = self.g[clave]
        nuevo  = self.f[clave]
        self.estado_actual = self._idx_estados[nuevo]
        self.historial_estados.append(nuevo)
        self.historial_salidas.append(salida)
        return salida

    def recorrido(self) -> str:
        return " → ".join(self.historial_estados)


# ══════════════════════════════════════════════════════════════
#  FÁBRICA DE LA MEF TCP/IP
#  Define explícitamente todos los elementos: S, I, O, f, g, s0
# ══════════════════════════════════════════════════════════════
def crear_mef() -> MEF:

    # ── S: Conjunto de estados ────────────────────────────────
    S = [
        Estado("S0_ESPERANDO",      "Esperando recibir una trama"),
        Estado("S1_LEYENDO",        "Leyendo los 32 bits de la trama"),
        Estado("S2_EXTRAYENDO",     "Extrayendo los 4 bits de control (pos 14-17)"),
        Estado("S3_PARIDAD",        "Verificando si el valor es par (C1)"),
        Estado("S4_COMPARANDO",     "Comparando con la lista del receptor (C2)"),
        Estado("S5_ACEPTADA",       "Trama válida: cumplió C1 y C2"),
        Estado("S6_RECHAZADA",      "Trama inválida: falló C1 o C2"),
        Estado("S7_CALCULANDO",     "Calculando porcentaje de error"),
        Estado("S8_TX_ACEPTADA",    "Transmisión aceptada: error < 20%"),
        Estado("S9_TX_RECHAZADA",   "Transmisión rechazada: error ≥ 20%"),
    ]

    # ── I: Alfabeto de entradas ───────────────────────────────
    I = [
        "trama_recibida",   # Se recibe una trama de 32 bits
        "bits_leidos",      # Se terminaron de leer los 32 bits
        "bits_extraidos",   # Se extrajeron los 4 bits de control
        "es_par",           # El valor decimal de los 4 bits es par
        "no_es_par",        # El valor decimal NO es par
        "coincide",         # Los 4 bits coinciden con el receptor
        "no_coincide",      # Los 4 bits NO coinciden con el receptor
        "hay_mas_tramas",   # Quedan tramas por procesar
        "fin_tramas",       # No quedan más tramas
        "error_bajo",       # Porcentaje de error < 20%
        "error_alto",       # Porcentaje de error >= 20%
    ]

    # ── O: Conjunto de salidas ────────────────────────────────
    O = [
        "INICIANDO_LECTURA",
        "BITS_COMPLETOS",
        "CONTROL_EXTRAIDO",
        "PARIDAD_OK",
        "PARIDAD_FALLO",
        "COMPARACION_OK",
        "COMPARACION_FALLO",
        "SIGUIENTE_TRAMA",
        "INICIANDO_CALCULO",
        "TRANSMISION_OK",
        "TRANSMISION_FALLO",
        "PROCESO_TERMINADO",
    ]

    # ── f: Tabla de transición  f(estado, entrada) → nuevo_estado ─
    f = {
        # S0 → S1: se recibe trama
        ("S0_ESPERANDO",    "trama_recibida"):  "S1_LEYENDO",

        # S1 → S2: se terminan de leer los 32 bits
        ("S1_LEYENDO",      "bits_leidos"):     "S2_EXTRAYENDO",

        # S2 → S3: se extraen los 4 bits de control
        ("S2_EXTRAYENDO",   "bits_extraidos"):  "S3_PARIDAD",

        # S3 → S4 si es par (pasa C1), → S6 si no es par
        ("S3_PARIDAD",      "es_par"):          "S4_COMPARANDO",
        ("S3_PARIDAD",      "no_es_par"):       "S6_RECHAZADA",

        # S4 → S5 si coincide (pasa C2), → S6 si no coincide
        ("S4_COMPARANDO",   "coincide"):        "S5_ACEPTADA",
        ("S4_COMPARANDO",   "no_coincide"):     "S6_RECHAZADA",

        # S5 y S6: ¿quedan más tramas?
        ("S5_ACEPTADA",     "hay_mas_tramas"):  "S0_ESPERANDO",
        ("S5_ACEPTADA",     "fin_tramas"):      "S7_CALCULANDO",
        ("S6_RECHAZADA",    "hay_mas_tramas"):  "S0_ESPERANDO",
        ("S6_RECHAZADA",    "fin_tramas"):      "S7_CALCULANDO",

        # S7: resultado del porcentaje de error
        ("S7_CALCULANDO",   "error_bajo"):      "S8_TX_ACEPTADA",
        ("S7_CALCULANDO",   "error_alto"):      "S9_TX_RECHAZADA",

        # S8 y S9: estados finales (lazos de estabilidad)
        ("S8_TX_ACEPTADA",  "fin_tramas"):      "S8_TX_ACEPTADA",
        ("S9_TX_RECHAZADA", "fin_tramas"):      "S9_TX_RECHAZADA",
    }

    # ── g: Tabla de salidas  g(estado, entrada) → salida ──────
    g = {
        ("S0_ESPERANDO",    "trama_recibida"):  "INICIANDO_LECTURA",
        ("S1_LEYENDO",      "bits_leidos"):     "BITS_COMPLETOS",
        ("S2_EXTRAYENDO",   "bits_extraidos"):  "CONTROL_EXTRAIDO",
        ("S3_PARIDAD",      "es_par"):          "PARIDAD_OK",
        ("S3_PARIDAD",      "no_es_par"):       "PARIDAD_FALLO",
        ("S4_COMPARANDO",   "coincide"):        "COMPARACION_OK",
        ("S4_COMPARANDO",   "no_coincide"):     "COMPARACION_FALLO",
        ("S5_ACEPTADA",     "hay_mas_tramas"):  "SIGUIENTE_TRAMA",
        ("S5_ACEPTADA",     "fin_tramas"):      "INICIANDO_CALCULO",
        ("S6_RECHAZADA",    "hay_mas_tramas"):  "SIGUIENTE_TRAMA",
        ("S6_RECHAZADA",    "fin_tramas"):      "INICIANDO_CALCULO",
        ("S7_CALCULANDO",   "error_bajo"):      "TRANSMISION_OK",
        ("S7_CALCULANDO",   "error_alto"):      "TRANSMISION_FALLO",
        ("S8_TX_ACEPTADA",  "fin_tramas"):      "PROCESO_TERMINADO",
        ("S9_TX_RECHAZADA", "fin_tramas"):      "PROCESO_TERMINADO",
    }

    s0 = S[0]  # S0_ESPERANDO es el estado inicial
    return MEF(S, I, O, f, g, s0)


# ══════════════════════════════════════════════════════════════
#  VALIDADOR DE TRAMA (usa la MEF)
# ══════════════════════════════════════════════════════════════
class ValidadorTrama:
    """
    Conduce la MEF a través de los pasos de validación de una trama.
    Toda decisión (par/impar, coincide/no) se toma con diccionarios.
    """

    # Mapas de decisión — reemplazan los if/elif
    _mapa_paridad    = {True: "es_par",    False: "no_es_par"}
    _mapa_coincide   = {True: "coincide",  False: "no_coincide"}
    _mapa_continuacion = {True: "hay_mas_tramas", False: "fin_tramas"}

    def __init__(self, mef: MEF, lista_receptor: list):
        self.mef            = mef
        self.lista_receptor = lista_receptor

    def _extraer_control(self, trama32: str) -> str:
        """Extrae los bits 14-17 (campo de control) de la trama."""
        return trama32[14:18]

    def validar(self, trama32: str, indice: int, hay_mas: bool) -> dict:
        """
        Procesa una trama completa a través de la MEF.
        Retorna un diccionario con todos los resultados.
        """
        self.mef.resetear()

        # Paso 1: recibir trama
        self.mef.procesar("trama_recibida")

        # Paso 2: leer 32 bits
        self.mef.procesar("bits_leidos")

        # Paso 3: extraer campo de control
        campo = self._extraer_control(trama32)
        self.mef.procesar("bits_extraidos")

        # Paso 4: verificar paridad (C1) — diccionario reemplaza if
        valor_decimal = int(campo, 2)
        es_par        = valor_decimal % 2 == 0
        self.mef.procesar(self._mapa_paridad[es_par])

        # Paso 5: comparar con receptor (C2) — solo si pasó C1
        receptor     = self.lista_receptor[indice]
        coincide     = False
        en_comparacion = self.mef.estado_actual.nombre == "S4_COMPARANDO"
        if en_comparacion:
            coincide = (campo == receptor)
            self.mef.procesar(self._mapa_coincide[coincide])

        aceptada = self.mef.estado_actual.nombre == "S5_ACEPTADA"

        # Paso 6: continuar o finalizar
        self.mef.procesar(self._mapa_continuacion[hay_mas])

        return {
            "trama":       trama32,
            "campo":       campo,
            "decimal":     valor_decimal,
            "es_par":      es_par,
            "receptor":    receptor,
            "coincide":    coincide,
            "aceptada":    aceptada,
            "recorrido":   self.mef.recorrido(),
            "salida_final": self.mef.historial_salidas[-1],
        }


# ══════════════════════════════════════════════════════════════
#  TRANSMISIÓN COMPLETA
# ══════════════════════════════════════════════════════════════
class Transmision:
    _mapa_umbral = {True: "error_bajo", False: "error_alto"}

    def __init__(self, tramas: list, lista_receptor: list):
        self.tramas         = tramas
        self.lista_receptor = lista_receptor
        self.mef            = crear_mef()
        self.validador      = ValidadorTrama(self.mef, lista_receptor)
        self.resultados     = []
        self.aceptadas      = 0

    def ejecutar(self):
        total = len(self.tramas)
        for i, trama in enumerate(self.tramas):
            hay_mas  = i < total - 1
            resultado = self.validador.validar(trama, i, hay_mas)
            self.resultados.append(resultado)
            # Contar sin if — diccionario
            _conteo = {True: 1, False: 0}
            self.aceptadas += _conteo[resultado["aceptada"]]

        rechazadas       = total - self.aceptadas
        self.pct_error   = (rechazadas / total) * 100

        # Decidir estado final con la MEF
        mef_final = crear_mef()
        for e in ["trama_recibida", "bits_leidos", "bits_extraidos",
                  "es_par", "coincide", "fin_tramas"]:
            mef_final.procesar(e)
        mef_final.procesar(self._mapa_umbral[self.pct_error < 20])
        self.estado_final = mef_final.estado_actual.nombre

    def imprimir_resultados(self):
        sep = "=" * 65
        print(f"\n{sep}")
        print("   SISTEMA DE VALIDACIÓN DE TRAMAS TCP/IP — MEF")
        print(f"{sep}")

        for i, r in enumerate(self.resultados):
            print(f"\n{'─'*65}")
            print(f"  TRAMA {i+1}")
            print(f"{'─'*65}")
            print(f"  Trama (32 bits) : {r['trama']}")
            print(f"  Campo ctrl(14-17): {r['campo']}  → decimal={r['decimal']}")
            print(f"  C1 ¿es par?     : {'✔ SÍ' if r['es_par'] else '✘ NO'}")
            print(f"  C2 receptor     : {r['receptor']}  ¿coincide? {'✔ SÍ' if r['coincide'] else '✘ NO'}")
            print(f"  Recorrido MEF   : {r['recorrido']}")
            print(f"  Salida          : {r['salida_final']}")
            print(f"  Resultado       : {'✔ ACEPTADA' if r['aceptada'] else '✘ RECHAZADA'}")

        total     = len(self.resultados)
        rechazadas = total - self.aceptadas
        print(f"\n{sep}")
        print("  RESUMEN FINAL")
        print(f"{sep}")
        print(f"  Total tramas    : {total}")
        print(f"  Aceptadas       : {self.aceptadas}")
        print(f"  Rechazadas      : {rechazadas}")
        print(f"  % error         : {self.pct_error:.1f}%")
        print(f"  Estado final    : {self.estado_final}")
        simbolo = "✔" if "ACEPTADA" in self.estado_final else "✘"
        print(f"\n  {simbolo} {self.estado_final}")
        print(f"{sep}\n")

    def imprimir_tablas(self):
        """Imprime las tablas f y g de la MEF para el informe."""
        mef = crear_mef()
        sep = "─" * 70
        print(f"\n{'='*70}")
        print("  TABLA f — Función de Transición  f(estado, entrada) → estado'")
        print(f"{'='*70}")
        print(f"  {'Estado actual':<25} {'Entrada':<20} {'Nuevo estado'}")
        print(sep)
        for (est, ent), nuevo in sorted(mef.f.items()):
            print(f"  {est:<25} {ent:<20} {nuevo}")
        print(f"\n{'='*70}")
        print("  TABLA g — Función de Salida  g(estado, entrada) → salida")
        print(f"{'='*70}")
        print(f"  {'Estado actual':<25} {'Entrada':<20} {'Salida'}")
        print(sep)
        for (est, ent), sal in sorted(mef.g.items()):
            print(f"  {est:<25} {ent:<20} {sal}")
        print()


# ══════════════════════════════════════════════════════════════
#  INGRESO DE DATOS
# ══════════════════════════════════════════════════════════════
def ingresar_manual():
    print("\n" + "=" * 65)
    print("  INGRESO DE DATOS")
    print("=" * 65)

    while True:
        try:
            n = int(input("\n  Cantidad de tramas (5-20): "))
            if 5 <= n <= 20: break
            print("  Debe ser entre 5 y 20.")
        except ValueError:
            print("  Ingrese un número válido.")

    print(f"\n  Ingrese {n} tramas de 32 bits:")
    print("  (los bits 14-17 son el campo de control)")
    tramas = []
    for i in range(n):
        while True:
            t = input(f"  Trama {i+1}: ").strip()
            if len(t) == 32 and all(b in "01" for b in t):
                tramas.append(t); break
            print("  ⚠ Debe tener exactamente 32 bits (solo 0 y 1).")

    print(f"\n  Ingrese la lista del receptor ({n} valores de 4 bits):")
    lista = []
    for i in range(n):
        while True:
            v = input(f"  Receptor[{i}]: ").strip()
            if len(v) == 4 and all(b in "01" for b in v):
                lista.append(v); break
            print("  ⚠ Debe tener exactamente 4 bits.")

    return tramas, lista


def demo():
    """Caso de prueba automático con 10 tramas."""
    print("\n  ─── MODO DEMO ───")
    tramas = [
        "11001010101010" + "1010" + "10101010101010",  # 10=par, receptor=1010 ✔
        "11001010101010" + "0110" + "10101010101010",  # 6=par,  receptor=0110 ✔
        "11001010101010" + "0011" + "10101010101010",  # 3=impar ✘
        "11001010101010" + "1100" + "10101010101010",  # 12=par, receptor=1111 ✘ no coincide
        "11001010101010" + "0101" + "10101010101010",  # 5=impar ✘
        "11001010101010" + "1110" + "10101010101010",  # 14=par, receptor=1110 ✔
        "11001010101010" + "1000" + "10101010101010",  # 8=par,  receptor=1000 ✔
        "11001010101010" + "0001" + "10101010101010",  # 1=impar ✘
        "11001010101010" + "0100" + "10101010101010",  # 4=par,  receptor=0100 ✔
        "11001010101010" + "1010" + "10101010101010",  # 10=par, receptor=1010 ✔
    ]
    lista = ["1010","0110","0011","1111","0101","1110","1000","0001","0100","1010"]
    return tramas, lista


# ══════════════════════════════════════════════════════════════
#  MENÚ PRINCIPAL
# ══════════════════════════════════════════════════════════════
def main():
    print("\n" + "=" * 65)
    print("  MEF — VALIDADOR DE TRAMAS TCP/IP")
    print("  M = (S, I, O, f, g, s0)")
    print("=" * 65)
    print("\n  1. Ingresar datos manualmente")
    print("  2. Ejecutar demo automático")
    print("  3. Ver tablas f y g de la MEF")

    _opciones = {
        "1": ingresar_manual,
        "2": demo,
    }

    op = input("\n  Seleccione (1-3): ").strip()

    if op == "3":
        Transmision([], []).imprimir_tablas()
        return

    handler = _opciones.get(op)
    if not handler:
        print("  Opción inválida."); return

    tramas, lista = handler()
    tx = Transmision(tramas, lista)
    tx.ejecutar()
    tx.imprimir_resultados()


if __name__ == "__main__":
    main()
