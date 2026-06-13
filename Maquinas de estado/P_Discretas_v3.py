# ============================================================
#  ANALIZADOR GRAMATICAL  G = (V, T, S, P)
#  Proyecto Matemáticas Discretas II  –  Univalle 2026
#
#  ALGORITMO DE PERTENENCIA: CYK (Cocke-Younger-Kasami)
#  ──────────────────────────────────────────────────────
#  Soporta CUALQUIER gramática libre de contexto.
#  Siempre termina. Complejidad O(n³ · |P|).
#  Convierte automáticamente a Forma Normal de Chomsky (FNC).
#  Reconstruye y muestra los pasos de derivación.
#
#  GENERADOR: BFS acotado por longitud máxima
#  ──────────────────────────────────────────────────────
#  Genera frases de menor a mayor longitud.
#  Siempre termina porque la longitud máxima acota el árbol.
# ============================================================

from itertools import combinations
from collections import deque


# ══════════════════════════════════════════════════════════════
#  CLASE PRODUCCION
#  Representa las producciones de un no terminal
# ══════════════════════════════════════════════════════════════
class Produccion:
    def __init__(self, origen: str):
        self.origen = origen
        self.lista  = []          # lista de strings (lados derechos)

    def agregar(self, prod: str):
        if prod not in self.lista:
            self.lista.append(prod)

    def eliminar(self, prod: str):
        if prod in self.lista:
            self.lista.remove(prod)

    def __str__(self):
        mostrar = ['ε' if p == '' else p for p in self.lista]
        return f"{self.origen} -> {' | '.join(mostrar)}"

    def __repr__(self):
        return self.__str__()


# ══════════════════════════════════════════════════════════════
#  CLASE ANALIZADOR GRAMATICAL
# ══════════════════════════════════════════════════════════════
class AnalizadorGramatical:
    def __init__(self):
        self.V  = set()          # No terminales
        self.T  = set()          # Terminales
        self.S  = ''             # Símbolo inicial
        self.P  = {}             # { str: Produccion }
        self._fnc_cache = None

    # ─────────────── UTILIDADES ───────────────────────────────
    def _norm(self, raw: str) -> str:
        return '' if raw.strip() in ('ε', 'epsilon', 'EPSILON') else raw.strip()

    def _mostrar(self, prod: str) -> str:
        return 'ε' if prod == '' else prod

    def _prods_de(self, A: str) -> list:
        """Retorna la lista de producciones del no terminal A."""
        return self.P[A].lista if A in self.P else []

    def _validar_derecha(self, lado: str):
        if lado == '': return True, None
        for s in lado:
            if s not in self.V and s not in self.T:
                return False, s
        return True, None

    def _tokenizar(self, prod_str: str, V, T) -> list:
        """
        Divide una cadena en lista de símbolos.
        Los no terminales (multi-carácter posibles) tienen prioridad.
        """
        if prod_str == '': return []
        resultado = []; i = 0
        while i < len(prod_str):
            match = None
            for nt in sorted(V, key=len, reverse=True):
                if prod_str[i:i+len(nt)] == nt:
                    match = nt; break
            if match:
                resultado.append(match); i += len(match)
            else:
                resultado.append(prod_str[i]); i += 1
        return resultado

    # ─────────────── INGRESO ──────────────────────────────────
    def ingresar_gramatica(self):
        print("\n" + "=" * 60)
        print("INGRESO DE GRAMÁTICA  G = (V, T, S, P)")
        print("=" * 60)

        print("\n1. VOCABULARIO V (no terminales, ej: S,A,B):")
        e = input("   Símbolos separados por comas: ").replace(" ", "").upper()
        self.V = set(e.split(',')) if e else set()

        print("\n2. TERMINALES T (ej: a,b,c):")
        e = input("   Símbolos separados por comas: ").replace(" ", "")
        self.T = set(e.split(',')) if e else set()

        print(f"\n3. SÍMBOLO INICIAL (opciones: {', '.join(sorted(self.V))}):")
        self.S = input("   Símbolo inicial: ").strip().upper()
        if self.S not in self.V:
            print("   ⚠ Advertencia: no está en V.")

        print("\n4. REGLAS DE PRODUCCIÓN")
        print("   Formato: A->α  |  'ε' para producción vacía  |  'fin' para terminar")
        self.P = {}
        while True:
            regla = input("   Regla: ").replace(" ", "")
            if regla.lower() == 'fin':
                if not self.P: print("   Debe ingresar al menos una regla."); continue
                break
            if '->' not in regla: print("   Error: falta '->'"); continue
            izq, der_raw = regla.split('->', 1)
            izq = izq.upper(); der = self._norm(der_raw)
            if izq not in self.V: print(f"   Error: '{izq}' no está en V."); continue
            ok, inv = self._validar_derecha(der)
            if not ok: print(f"   Error: símbolo '{inv}' no está en V ni en T."); continue
            if izq not in self.P: self.P[izq] = Produccion(izq)
            self.P[izq].agregar(der)
            print(f"   ✔ Agregado: {izq} -> {self._mostrar(der)}")
        self._fnc_cache = None

    # ─────────────── MODIFICAR ────────────────────────────────
    def modificar_gramatica(self):
        while True:
            print("\n" + "=" * 60)
            print("MODIFICAR GRAMÁTICA")
            print("=" * 60)
            print("1. Modificar V  2. Modificar T  3. Modificar S")
            print("4. Modificar P  5. Ver gramática  6. Volver")
            op = input("\nSeleccione: ").strip()
            if op == "1":
                print(f"   V actual: {self.V}")
                e = input("   Nuevo V: ").replace(" ", "").upper()
                self.V = set(e.split(',')) if e else set()
                print("   V actualizado.")
            elif op == "2":
                print(f"   T actual: {self.T}")
                e = input("   Nuevo T: ").replace(" ", "")
                self.T = set(e.split(',')) if e else set()
                print("   T actualizado.")
            elif op == "3":
                print(f"   S actual: {self.S}")
                nuevo = input("   Nuevo S: ").strip().upper()
                if nuevo in self.V: self.S = nuevo; print("   S actualizado.")
                else: print("   Error: no pertenece a V.")
            elif op == "4":
                self._menu_reglas()
            elif op == "5":
                self.mostrar_gramatica()
            elif op == "6":
                break
            else:
                print("   Opción inválida.")
            self._fnc_cache = None

    def _menu_reglas(self):
        lista = []
        print("\nReglas actuales:")
        for A in sorted(self.P):
            for prod in self.P[A].lista:
                print(f"  {len(lista)}. {A} -> {self._mostrar(prod)}")
                lista.append((A, prod))
        print("\n1. Agregar  2. Eliminar  3. Eliminar todas")
        sub = input("Seleccione: ").strip()
        if sub == "1":
            regla = input("Nueva regla (A->α): ").replace(" ", "")
            if '->' not in regla: print("Formato incorrecto."); return
            A, raw = regla.split('->', 1); A = A.upper(); α = self._norm(raw)
            if A not in self.V: print("A no pertenece a V."); return
            ok, inv = self._validar_derecha(α)
            if not ok: print(f"Símbolo '{inv}' no está en V ni en T."); return
            if A not in self.P: self.P[A] = Produccion(A)
            self.P[A].agregar(α)
            print(f"✔ {A} -> {self._mostrar(α)}")
        elif sub == "2":
            try:
                n = int(input("Número: ")); A, prod = lista[n]
                self.P[A].eliminar(prod)
                if not self.P[A].lista: del self.P[A]
                print("Eliminada.")
            except (ValueError, IndexError): print("Índice inválido.")
        elif sub == "3":
            self.P = {}; print("Todas eliminadas.")

    # ─────────────── MOSTRAR ──────────────────────────────────
    def mostrar_gramatica(self):
        print("\n" + "=" * 60)
        print("GRAMÁTICA ACTUAL")
        print("=" * 60)
        print(f"  V = {{{', '.join(sorted(self.V))}}}")
        print(f"  T = {{{', '.join(sorted(self.T))}}}")
        print(f"  S = {self.S}")
        print("  P:")
        for A in sorted(self.P):
            print(f"    {self.P[A]}")

    # ══════════════════════════════════════════════════════════
    #  CONVERSIÓN A FNC (interna, no modifica la gramática)
    # ══════════════════════════════════════════════════════════
    def _convertir_FNC(self):
        V = set(self.V); T = set(self.T); S = self.S
        # Convertir a listas de símbolos
        P = {A: [self._tokenizar(p, self.V, self.T) for p in self.P[A].lista]
             for A in self.P}
        cont = [0]
        def nuevo_nt():
            cont[0] += 1; nt = f"_N{cont[0]}"; V.add(nt); return nt

        # Paso 1: NULLABLE
        nullable = set()
        cambiado = True
        while cambiado:
            cambiado = False
            for A, prods in P.items():
                if A in nullable: continue
                for prod in prods:
                    if prod == [] or all(s in nullable for s in prod):
                        nullable.add(A); cambiado = True; break

        # Paso 2: Eliminar ε
        nuevo_P = {}
        for A, prods in P.items():
            nuevas = []
            for prod in prods:
                pos_null = [i for i,s in enumerate(prod) if s in nullable]
                for r in range(len(pos_null)+1):
                    for omitir in combinations(pos_null, r):
                        nueva = [s for i,s in enumerate(prod) if i not in omitir]
                        if nueva != [] or A == S:
                            if nueva not in nuevas: nuevas.append(nueva)
            nuevo_P[A] = nuevas
        P = nuevo_P

        # Paso 3: Eliminar unitarias
        cambiado = True
        while cambiado:
            cambiado = False
            for A in list(P.keys()):
                for prod in list(P[A]):
                    if len(prod) == 1 and prod[0] in V:
                        B = prod[0]; P[A].remove(prod)
                        for p in P.get(B, []):
                            if p not in P[A]: P[A].append(p)
                        cambiado = True; break
                if cambiado: break

        # Paso 4: Aislar terminales
        term_map = {}
        nuevo_P = {A: [] for A in P}
        for A, prods in P.items():
            for prod in prods:
                if len(prod) >= 2:
                    nueva = []
                    for s in prod:
                        if s in T:
                            if s not in term_map:
                                nt = nuevo_nt(); term_map[s] = nt
                                nuevo_P[nt] = [[s]]
                            nueva.append(term_map[s])
                        else: nueva.append(s)
                    nuevo_P[A].append(nueva)
                else: nuevo_P[A].append(prod)
        P = nuevo_P

        # Paso 5: Binarizar
        cambiado = True
        while cambiado:
            cambiado = False
            nuevo_P = {A: [] for A in P}
            for A, prods in P.items():
                for prod in prods:
                    if len(prod) > 2:
                        nt = nuevo_nt()
                        nuevo_P[A].append([prod[0], nt])
                        if nt not in nuevo_P: nuevo_P[nt] = []
                        nuevo_P[nt].append(prod[1:])
                        cambiado = True
                    else: nuevo_P[A].append(prod)
            P = nuevo_P

        return V, T, S, P, nullable

    # ══════════════════════════════════════════════════════════
    #  PUNTO 2: PERTENENCIA — CYK con reconstrucción de derivación
    # ══════════════════════════════════════════════════════════
    def pertenece_a_gramatica(self, frase: str):
        print(f"\nVerificando si '{self._mostrar(frase)}' pertenece...")
        invalidos = [c for c in frase if c not in self.T]
        if invalidos:
            print(f"  Error: símbolo(s) {invalidos} no pertenecen a T.")
            return False

        if self._fnc_cache is None:
            print("  (Convirtiendo gramática a FNC...)")
            self._fnc_cache = self._convertir_FNC()

        _, _, S_f, P_f, nullable = self._fnc_cache
        pertenece = self._cyk(frase, S_f, P_f, nullable)

        if pertenece:
            print("  ✔ SÍ pertenece a la gramática.")
            # Reconstruir derivación usando DFS directo sobre la gramática original
            derivacion = self._reconstruir_derivacion(frase)
            if derivacion:
                print("\n  Derivación:")
                for paso in derivacion:
                    print(f"    => {self._mostrar(paso)}")
        else:
            print("  ✘ NO pertenece a la gramática.")
        return pertenece

    def _cyk(self, frase, S, P, nullable) -> bool:
        """
        Algoritmo CYK puro — verifica pertenencia.
        Siempre termina. Complejidad O(n³·|P|).
        """
        if frase == '': return S in nullable
        n = len(frase)
        tabla = [[set() for _ in range(n)] for _ in range(n)]
        for i, c in enumerate(frase):
            for A, prods in P.items():
                for prod in prods:
                    if prod == [c]: tabla[i][i].add(A)
        for largo in range(2, n+1):
            for i in range(n-largo+1):
                j = i+largo-1
                for k in range(i, j):
                    for A, prods in P.items():
                        for prod in prods:
                            if len(prod) == 2:
                                B, C = prod
                                if B in tabla[i][k] and C in tabla[k+1][j]:
                                    tabla[i][j].add(A)
        return S in tabla[0][n-1]

    def _reconstruir_derivacion(self, frase: str):
        """
        DFS acotado sobre la gramática ORIGINAL para encontrar
        y mostrar los pasos de derivación hasta llegar a 'frase'.
        Retorna lista de pasos o None si no encuentra en el límite.
        """
        limite = max(30, len(frase) * 3)

        def dfs(cadena, pasos, prof):
            if cadena == frase:
                return pasos
            if prof == 0 or len(cadena) > len(frase) + 5:
                return None
            for i, c in enumerate(cadena):
                if c in self.V:
                    for prod in self._prods_de(c):
                        nueva = cadena[:i] + prod + cadena[i+1:]
                        resultado = dfs(nueva, pasos + [nueva], prof - 1)
                        if resultado:
                            return resultado
                    break
            return None

        return dfs(self.S, [self.S], limite)

    # ══════════════════════════════════════════════════════════
    #  PUNTO 3: GENERAR FRASES — BFS acotado
    # ══════════════════════════════════════════════════════════
    def generar_frases(self, max_frases=50, max_longitud=20):
        """
        BFS acotado: explora derivaciones de menor a mayor longitud.
        Siempre termina porque ninguna cadena supera max_longitud.
        """
        print(f"\nGenerando hasta {max_frases} frases (longitud máx={max_longitud})...\n")
        generadas = []; visitados = {self.S}
        cola = deque([self.S])

        while cola and len(generadas) < max_frases:
            cadena = cola.popleft()
            if all(c in self.T for c in cadena):
                generadas.append(cadena if cadena else 'ε'); continue
            if cadena == '':
                generadas.append('ε'); continue
            for i, c in enumerate(cadena):
                if c in self.V:
                    for prod in self._prods_de(c):
                        nueva = cadena[:i] + prod + cadena[i+1:]
                        if len(nueva) <= max_longitud and nueva not in visitados:
                            visitados.add(nueva); cola.append(nueva)
                    break

        if not generadas:
            print(f"  No se generaron frases con longitud ≤ {max_longitud}.")
            print("  Intente aumentar la longitud máxima.")
        else:
            print(f"  Se generaron {len(generadas)} frase(s):\n")
            for i, f in enumerate(generadas, 1):
                print(f"  {i:>3}. {f}")
        return generadas

    # ─────────────── MENÚ PRINCIPAL ───────────────────────────
    def ejecutar(self):
        self.ingresar_gramatica()
        while True:
            print("\n" + "=" * 60)
            print("MENÚ PRINCIPAL")
            print("=" * 60)
            print("1. Ver gramática")
            print("2. Modificar gramática")
            print("3. Verificar pertenencia  [CYK + derivación]")
            print("4. Generar frases         [BFS acotado]")
            print("5. Ingresar nueva gramática")
            print("6. Salir")
            op = input("\nSeleccione: ").strip()
            if op == "1":
                self.mostrar_gramatica()
            elif op == "2":
                self.modificar_gramatica()
            elif op == "3":
                if not self.P: print("No hay gramática cargada."); continue
                while True:
                    frase = input("\nFrase (Enter para volver): ").strip()
                    if not frase: break
                    self.pertenece_a_gramatica(frase)
            elif op == "4":
                if not self.P: print("No hay gramática cargada."); continue
                try: n = int(input("¿Cuántas frases? (10-50): ")); n = max(10, min(50, n))
                except ValueError: n = 50
                try: L = int(input("Longitud máxima (recomendado 10-20): ")); L = max(2, L)
                except ValueError: L = 20
                self.generar_frases(n, L)
            elif op == "5":
                self.ingresar_gramatica()
            elif op == "6":
                print("\n¡Hasta luego!"); break
            else:
                print("Opción inválida.")


def main():
    AnalizadorGramatical().ejecutar()

if __name__ == "__main__":
    main()
