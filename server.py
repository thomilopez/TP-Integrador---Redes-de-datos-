"""
Servidor UDP con verificación CRC y simulación de errores.
Materia: Redes de Datos - Universidad de Pilar
Docente: Mariana Gil
Alumnos: Luciano Eurolo, Thomas Lopez

Objetivo:
- Recibir mensajes desde un cliente UDP.
- Calcular y verificar el CRC.
- Responder con ACK o NACK según corresponda.
- (Opcional) Simular errores en los datos recibidos.
"""

import socket
import random


# ===================== CONFIGURACIÓN =====================
HOST = "0.0.0.0"  # Dirección IP local
PORT = 50000        # Puerto de escucha del servidor
ERROR_PROB = 0.2    # Probabilidad de error (20%)
# ==========================================================


# ------------------ FUNCIÓN CRC ------------------
def crc16_ccitt(data: bytes) -> int:
    """
    Calcula el CRC16-CCITT del mensaje recibido (Polinomio 0x1021).
    Esta es una implementación estándar bit a bit.
    """
    crc = 0xFFFF  # Valor inicial
    poly = 0x1021 # Polinomio G(x) = x^16 + x^12 + x^5 + 1
    
    for byte in data:
        # Añade el byte al CRC
        crc ^= (byte << 8)
        # Procesa cada bit del byte
        for _ in range(8):
            if (crc & 0x8000):
                # Si el bit más significativo es 1, aplica XOR con el polinomio
                crc = (crc << 1) ^ poly
            else:
                # Si es 0, solo desplaza
                crc = (crc << 1)
                
    return crc & 0xFFFF # Retorna el valor de 16 bits


# ------------------ SIMULACIÓN DE ERRORES ------------------
def maybe_corrupt(data: bytes, p: float) -> bytes:
    """
    Con cierta probabilidad p, altera un bit aleatorio del paquete.
    """
    if random.random() < p:
        # Se simula un error
        print("[Servidor] ! Simulando corrupción de paquete !")
        
        # Convertimos los bytes inmutables a un bytearray mutable
        data_array = bytearray(data)
        
        # Elegimos un índice de byte aleatorio
        byte_index = random.randint(0, len(data_array) - 1)
        # Elegimos una posición de bit aleatoria (0-7)
        bit_pos = random.randint(0, 7)
        
        # Alteramos ese bit usando una máscara XOR
        # (1 << bit_pos) crea un número como 00010000 (si bit_pos=4)
        data_array[byte_index] ^= (1 << bit_pos)
        
        # Devolvemos los bytes corruptos
        return bytes(data_array)
    
    # No se simula error
    return data


# ------------------ PROGRAMA PRINCIPAL ------------------
def main():
    print(f"[Servidor] Escuchando en {HOST}:{PORT}")

    # --- TODO: crear el socket y hacer bind() ---
    # Usamos SOCK_DGRAM para UDP

    # El 'with' asegura que el socket se cierre al terminar
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind((HOST, PORT))

        while True:
            # --- TODO: recibir datos del cliente ---
            print("\n[Servidor] Esperando mensaje...")
            # recvfrom recibe (datos_crudos, direccion_del_cliente)
            packet_raw, client_addr = sock.recvfrom(1024) # Buffer de 1024 bytes
            
            # --- TODO: aplicar maybe_corrupt() ---
            packet = maybe_corrupt(packet_raw, ERROR_PROB)

            # Estructura del paquete que esperamos (definida por el cliente):
            # [SEQ: 1 byte] [CRC: 2 bytes] [PAYLOAD: n bytes]
            
            try:
                # --- TODO: separar mensaje y CRC ---
                # Desempaquetamos el paquete
                seq_rcv = int.from_bytes(packet[0:1], 'big')
                crc_rcv = int.from_bytes(packet[1:3], 'big')
                msg_rcv = packet[3:] # El resto es el mensaje
                
                print(f"[Servidor] Recibido Paquete {seq_rcv} de {client_addr}")
                print(f"[Servidor]   -> CRC Recibido: {hex(crc_rcv)}")
                print(f"[Servidor]   -> Mensaje: {msg_rcv.decode('utf-8')}")

                # --- TODO: recalcular CRC del mensaje ---
                # El CRC se calcula sobre (SEQ + MENSAJE)
                data_to_check = packet[0:1] + msg_rcv
                crc_calc = crc16_ccitt(data_to_check)
                print(f"[Servidor]   -> CRC Calculado: {hex(crc_calc)}")
                
                # --- TODO: comparar CRC recibido con el recalculado ---
                if crc_rcv == crc_calc:
                    # CRC coincide, el paquete es válido
                    print("[Servidor] OK: CRC Coincide.")
                    response_msg = f"ACK {seq_rcv}"
                else:
                    # CRC no coincide, paquete corrupto
                    print("[Servidor] ERROR: CRC NO Coincide.")
                    response_msg = f"NACK {seq_rcv}"

                # --- TODO: responder con "ACK <seq>" o "NACK <seq>" ---
                sock.sendto(response_msg.encode('utf-8'), client_addr)
                print(f"[Servidor] Enviando respuesta: {response_msg}")

            except (IndexError, UnicodeDecodeError) as e:
                # Captura paquetes muy cortos (corruptos) o con texto inválido
                print(f"[Servidor] ERROR: Paquete malformado de {client_addr}. Descartando. {e}")
                # No respondemos nada, el cliente lo tomará como timeout
                pass

if __name__ == "__main__":
    main()