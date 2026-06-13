class AnalizadorGramatical:
    def __init__(self):
        self.V = set()  # No terminales
        self.T = set()  # Terminales
        self.S = ''     # Símbolo inicial
        self.P = {}     # Reglas

    # ----------------- UTILIDADES -----------------
    def _normalizar_produccion_entrada(self, raw):  #Verifica si en el lado derecho se ingreso épsilon convierte a cadena vacía
        if raw == 'ε':
            return ''
        return raw

    def _produccion_a_mostrar(self, prod):  # Convierte cadena vacía a épsilon para mostrar
        return 'ε' if prod == '' else prod

    def _validar_lado_derecho(self, lado_der): # Verifica que los símbolos del lado derecho pertenezcan a V o T
        if lado_der == '':                      # 
            return True, None
        for simbolo in lado_der:
            if simbolo not in self.V and simbolo not in self.T: 
                return False, simbolo
        return True, None

    # ----------------- INGRESO GRAMÁTICA -----------------
    def ingresar_gramatica(self):
        print("\n" + "="*60)
        print("INGRESO DE GRAMÁTICA")
        print("="*60)

        print("\n1. VOCABULARIO (No terminales, ej: S,A,B):")
        entrada_v = input("   Ingrese los símbolos separados por comas: ").replace(" ", "").upper()    # Convierte a mayúsculas y elimina espacios
        self.V = set(entrada_v.split(',')) if entrada_v else set() # Si no hay entrada, conjunto vacío

        print("\n2. TERMINALES (ej: a,b,c):")
        entrada_t = input("   Ingrese los símbolos separados por comas: ").replace(" ", "")   # Elimina espacios
        self.T = set(entrada_t.split(',')) if entrada_t else set() # Si no hay entrada, conjunto vacío 

        print("\n3. SÍMBOLO INICIAL:")
        print(f"   Opciones: {', '.join(sorted(self.V))}") # Muestra opciones de no terminales
        self.S = input("   Ingrese el símbolo inicial: ").upper() # Convierte a mayúsculas

        if self.S not in self.V: # Verifica que el símbolo inicial pertenezca a V
            print("   Advertencia: El símbolo inicial no está en V.")

        print("\n4. REGLAS DE PRODUCCIÓN:")
        self.P = {}

        while True:  # Ingreso de reglas
            regla = input("   Regla (A->α) o 'fin': ").replace(" ", "") # Elimina espacios
            if regla.lower() == 'fin': # Finaliza ingreso de reglas
                if not self.P: # Verifica que haya al menos una regla
                    print("Debe ingresar al menos una regla.")
                    continue
                break

            if '->' not in regla: # Verifica formato correcto
                print("Error: falta '->'")
                continue

            izquierda, derecha_raw = regla.split('->') #separa lado izquierdo y derecho
            izquierda = izquierda.upper() # Convierte a mayúsculas
            derecha = self._normalizar_produccion_entrada(derecha_raw) # Normaliza lado derecho

            if izquierda not in self.V: # Verifica que el lado izquierdo pertenezca a V
                print(f"Error: {izquierda} no está en V.")
                continue

            valido, inval = self._validar_lado_derecho(derecha) # Verifica que el lado derecho pertenezca a V o T
            if not valido:
                print(f"Error: símbolo '{inval}' no está en V ni en T")
                continue

            self.P.setdefault(izquierda, []).append(derecha)  # Agrega la regla a P en un formato de lista
            print(f"   Agregado: {izquierda} -> {self._produccion_a_mostrar(derecha)}") # Muestra la regla agregada

    # ----------------- MODIFICAR -----------------
    def modificar_gramatica(self):
        while True:  # Bucle para modificar gramática 
            print("\n" + "="*60)
            print("MODIFICAR GRAMÁTICA")
            print("="*60)
            print("1. Modificar V")
            print("2. Modificar T")
            print("3. Modificar S")
            print("4. Modificar P")
            print("5. Ver gramática")
            print("6. Volver")

            op = input("\nSeleccione: ") # Opción de modificación

            if op == "1":
                print(f"V actual: {self.V}") # Muestra V actual
                entrada = input("Nuevo V: ").replace(" ", "").upper() #  Ingresa nuevo V, convierte a mayúsculas y elimina espacios
                self.V = set(entrada.split(',')) if entrada else set() # Verifica si hay entrada, si no conjunto vacío
                print("V actualizado.") # Muestra confirmación

            elif op == "2": 
                print(f"T actual: {self.T}") # Muestra T actual
                entrada = input("Nuevo T: ").replace(" ", "") # Ingresa nuevo T y elimina espacios
                self.T = set(entrada.split(',')) if entrada else set() # Verifica si hay entrada, si no conjunto vacío
                print("T actualizado.")

            elif op == "3":
                print(f"S actual: {self.S}") # Muestra S actual
                nuevo = input("Nuevo S: ").upper() # Ingresa nuevo S y convierte a mayúsculas
                if nuevo in self.V: # Verifica que el nuevo S pertenezca a V
                    self.S = nuevo # Actualiza S
                    print("S actualizado.") # Muestra confirmación
                else: 
                    print("Error: no pertenece a V.") # De lo contrario muestra error

            elif op == "4": # Modificar reglas
                print("\nReglas actuales:") # Muestra reglas actuales
                for A in self.P: # Recorre las reglas
                    for prod in self.P[A]: # Recorre las producciones de cada regla y las muestra  
                        print(f"  {A} -> {self._produccion_a_mostrar(prod)}") # Muestra reglas 

                sub = input("\n1. Agregar  2. Eliminar  3. Eliminar todas: ") # Submenú para agregar, eliminar o eliminar todas las reglas

                if sub == "1": # Agregar regla
                    regla = input("Nueva regla (A->α): ").replace(" ", "") # Ingresa nueva regla y elimina espacios
                    if "->" not in regla: # Verifica formato correcto, si no muestra error
                        print("Formato incorrecto.")
                        continue
                    A, raw = regla.split("->") # Separa lado izquierdo y derecho
                    A = A.upper() # Convierte a mayúsculas
                    α = self._normalizar_produccion_entrada(raw) # Normaliza lado derecho
                    if A in self.V: # Verifica que el lado izquierdo pertenezca a V
                        self.P.setdefault(A, []).append(α) # Agrega la regla a P en formato de lista
                        print(f"Agregado: {A} -> {self._produccion_a_mostrar(α)}") # Muestra confirmación
                    else:
                        print("A no pertenece a V.") # Muestra error si no pertenece a V

                elif sub == "2": # Eliminar regla
                    lista = [] # Lista temporal para mostrar reglas con índices
                    print("\nSeleccione regla:")
                    idx = 0 # Índice inicial
                    for A in self.P: # Recorre reglas
                        for prod in self.P[A]: # Recorre producciones y las muestra con índice 
                            print(f"{idx}. {A} -> {self._produccion_a_mostrar(prod)}")  # Muestra regla con índice
                            lista.append((A, prod)) # Agrega a lista temporal
                            idx += 1 # Incrementa índice
                    try:
                        n = int(input("Número: "))  # Ingresa índice a eliminar
                        A, prod = lista[n]  # Obtiene regla correspondiente
                        self.P[A].remove(prod) # Elimina la producción de la regla
                        if not self.P[A]: # Si no quedan producciones, elimina la regla completa
                            del self.P[A]  # Elimina regla completa
                        print("Regla eliminada.")
                    except:
                        print("Índice inválido.")

                elif sub == "3": # Eliminar todas las reglas 
                    self.P = {} # Reinicia P 
                    print("Todas las reglas eliminadas.")

            elif op == "5":     # Muestra gramática actual
                self.mostrar_gramatica() # Llama a la función mostrar_gramatica()

            elif op == "6": # Volver al menú principal
                break

            else:
                print("Opción inválida.")

    # ----------------- MOSTRAR -----------------
    def mostrar_gramatica(self): # Función para mostrar la gramática actual
        print("\n" + "="*60)
        print("GRAMÁTICA ACTUAL")
        print("="*60)
        print(f"V = {self.V}") # Imprime no terminales
        print(f"T = {self.T}") # Imprime terminales
        print(f"S = {self.S}\n") # Imprime símbolo inicial

        print("P:") # Imprime reglas de producción
        for A in self.P: # Recorre reglas
            prods = [self._produccion_a_mostrar(p) for p in self.P[A]] # Prepara producciones para mostrar
            print(f"  {A} -> {' | '.join(prods)}") # Muestra regla con producciones separadas por '|'

    # ----------------- PERTENECE -----------------
    def pertenece_a_gramatica(self, frase): # Verifica si una frase pertenece a la gramática
        print(f"\nVerificando si '{frase}' pertenece...") # Muestra frase a verificar

        if any(c not in self.T for c in frase): # Verifica que todos los símbolos de la frase pertenezcan a T
            print("Error: la frase contiene símbolos fuera de T.") # Muestra error si hay símbolos inválidos
            return False

        return self._bfs_derivacion(frase) # Llama a la función de búsqueda en anchura para verificar pertenencia

    def _bfs_derivacion(self, frase): # Búsqueda en anchura para derivación
        from collections import deque # Importa deque para cola eficiente
        cola = deque([self.S]) # Inicializa cola con el símbolo inicial
        visit = {self.S} # Conjunto de visitados para evitar ciclos 

        while cola: # Mientras haya elementos en la cola
            cadena = cola.popleft() # Extrae el primer elemento de la cola

            if cadena == frase: # Si la cadena coincide con la frase, pertenece a la gramática
                return True # Retorna True si pertenece

            for i, c in enumerate(cadena): # Recorre la cadena para expandir el primer no terminal
                if c in self.V: # Si el símbolo es un no terminal
                    for prod in self.P.get(c, []): # Recorre las producciones del no terminal
                        nueva = cadena[:i] + prod + cadena[i+1:] # Genera nueva cadena con la producción aplicada
                        if len(nueva) <= len(frase) + 3 and nueva not in visit: # Verifica longitud y si no ha sido visitada
                            visit.add(nueva) # Marca como visitada
                            cola.append(nueva) # Agrega a la cola para seguir expandiendo
                    break
        return False

    # ----------------- NUEVO: GENERAR FRASES -----------------
    def generar_frases(self, max_frases=50): # Genera frases que la gramática puede producir
        print("\nGenerando frases que la gramática puede producir...\n")

        generadas = [] # Lista para almacenar frases generadas
        cola = [self.S] # Cola inicial con el símbolo inicial
        visit = {self.S} # Conjunto de visitados para evitar ciclos

        while cola and len(generadas) < max_frases: # Mientras haya elementos en la cola y no se hayan generado el máximo de frases
            cadena = cola.pop(0) # Extrae el primer elemento de la cola

            # si la cadena es completamente terminal → frase válida
            if all(c in self.T for c in cadena):  # Verifica si todos los símbolos son terminales
                if cadena not in generadas: # Evita duplicados
                    generadas.append(cadena) # Agrega a la lista de frases generadas
                continue

            # expandir primer no terminal
            for i, c in enumerate(cadena): # Recorre la cadena para expandir el primer no terminal
                if c in self.V: # Si el símbolo es un no terminal
                    for prod in self.P.get(c, []): # Recorre las producciones del no terminal
                        nueva = cadena[:i] + prod + cadena[i+1:] # Genera nueva cadena con la producción aplicada
                        if len(nueva) > 12:
                            continue
                        if nueva not in visit: # Verifica si no ha sido visitada
                            visit.add(nueva) # Marca como visitada
                            cola.append(nueva) # Agrega a la cola para seguir expandiendo
                    break

        if not generadas:  # Si no se generaron frases
            print("No fue posible generar frases.")
        else:
            for i,f in enumerate(generadas,1): # Muestra las frases generadas
                print(f"{i}. {f}") # Muestra frase generada
        
        return generadas

    # ----------------- EJECUTAR -----------------
    def ejecutar(self):

        self.ingresar_gramatica()

        while True:
            print("\n" + "="*60)
            print("MENÚ PRINCIPAL")
            print("="*60)
            print("1. Ver gramática")
            print("2. Modificar gramática")
            print("3. Verificar si una frase pertenece")
            print("4. Ingresar nueva gramática")
            print("5. Generar frases (Nuevo Punto 3)")
            print("6. Salir")

            op = input("\nSeleccione una opción: ")

            if op == "1":
                self.mostrar_gramatica()

            elif op == "2":
                self.modificar_gramatica()

            elif op == "3":
                frase = input("Ingrese la frase: ")
                print("✔ Sí pertenece" if self.pertenece_a_gramatica(frase) else "✗ No pertenece")

            elif op == "4":
                self.ingresar_gramatica()

            elif op == "5":
                self.generar_frases()

            elif op == "6":
                print("¡Hasta luego!")
                break

            else:
                print("Opción inválida.")


# ----------------- MAIN -----------------
def main():
    analizador = AnalizadorGramatical()
    analizador.ejecutar() 

if __name__ == "__main__":
    main()
