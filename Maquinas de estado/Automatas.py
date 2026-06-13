def fsm_mod2(bits):
    # Autómata módulo 2: q0 = par (acepta), q1 = impar
    estado = 0  # q0
    for b in bits:
        estado = (estado * 2 + int(b)) % 2
    return estado == 0  # múltiplo de 2


def fsm_mod5_sum(bits5, bits_lista):
    # Número de 5 bits
    N1 = int(bits5, 2)
    # Número de la lista de 4 bits
    N2 = int(bits_lista, 2)
    return (N1 + N2) % 5 == 0


def validar_trama(bits, bits_lista):
    # bits = 5 bits recibidos
    # bits_lista = 4 bits de la posición correspondiente
    c1 = fsm_mod2(bits)
    c2 = fsm_mod5_sum(bits, bits_lista)
    return c1 and c2


def main():
    print("=== SISTEMA DE VALIDACIÓN TCP/IP AUMENTADO ===")

    # Leer número de tramas
    n = int(input("Cantidad de tramas (5 a 20): "))
    while n < 5 or n > 20:
        n = int(input("Incorrecto. Ingrese entre 5 y 20: "))

    # Leer lista de validación
    lista_validacion = []
    print("\nIngrese la lista de validación (4 bits por posición):")
    for i in range(n):
        bits_lista = input(f"Valor lista[{i}] (4 bits): ")
        while len(bits_lista) != 4 or any(b not in "01" for b in bits_lista):
            bits_lista = input("Formato inválido. Ingrese 4 bits: ")
        lista_validacion.append(bits_lista)

    # Validación de tramas
    print("\n--- Ingreso de tramas ---")
    tramas_validas = 0

    for i in range(n):
        print(f"\nTrama {i}")
        bits = ""
        for j in range(4):
            b = input(f"Ingrese bit {j+1} de la trama {i} (0/1): ")
            while b not in ("0", "1"):
                b = input("Bit inválido. Ingrese 0 o 1: ")
            bits += b

        es_valida = validar_trama(bits, lista_validacion[i])
        print("Trama válida" if es_valida else "Trama inválida")

        if es_valida:
            tramas_validas += 1

    # Porcentaje de error de transmisión
    errores = n - tramas_validas
    porcentaje_error = (errores / n) * 100

    print("\nRESULTADO DE LA TRANSMISIÓN:")
    print(f"Tramas correctas: {tramas_validas}/{n}")
    print(f"Error de transmisión: {porcentaje_error:.2f}%")

    if porcentaje_error < 20:
        print("=> TRANSMISIÓN ACEPTADA")
    else:
        print("=> TRANSMISIÓN RECHAZADA")


if __name__ == "__main__":
    main()
