"""
Cliente UDP con verificación CRC y retransmisión.
Materia: Redes de Datos - Universidad de Pilar
Docente: Mariana Gil
Alumnos: Luciano Eurolo, Thomas Lopez

Objetivo:
- Enviar mensajes al servidor.
- Calcular CRC y adjuntarlo al mensaje.
- Esperar respuesta (ACK/NACK).
- Retransmitir si hay error o timeout.
"""

import socket
import time

# ===================== CONFIGURACIÓN =====================
SERVER_HOST = "192.168.1.37"  # IP del servidor
SERVER_PORT = 50000        # Puerto del servidor
TIMEOUT_S = 1.0            # Tiempo máximo de espera (segundos)
MAX_RETRIES = 5            # Cantidad máxima de reintentos
# ==========================================================


# ------------------ FUNCIÓN CRC ------------------
def crc16_ccitt(data: bytes) -> int:
    """
    Calcula el CRC16-CCITT del mensaje a enviar (Polinomio 0x1021).
    """
    crc = 0xFFFF  # Valor inicial
    poly = 0x1021 # Polinomio G(x) = x^16 + x^12 + x^5 + 1
    
    for byte in data:
        crc ^= (byte << 8)
        for _ in range(8):
            if (crc & 0x8000):
                crc = (crc << 1) ^ poly
            else:
                crc = (crc << 1)
                
    return crc & 0xFFFF # Retorna el valor de 16 bits


# ------------------ ENVÍO CON RETRANSMISIÓN ------------------
def send_with_retries(sock, server_addr, seq, message):
    """
    Envía un mensaje con número de secuencia 'seq' y retransmite
    si no recibe un ACK en el tiempo establecido.
    Retorna True si el envío fue exitoso (recibió ACK), False si no.
    """
    # --- TODO: implementar el envío, espera de respuesta y reintentos ---
    
    # 1. Preparar el paquete
    print(f"[Cliente] Preparando Paquete {seq}...")
    
    # Codificamos el mensaje a bytes
    message_bytes = message.encode('utf-8')
    
    # El CRC se calcula sobre (SEQ + MENSAJE)
    # Convertimos 'seq' (0 o 1) a 1 byte
    seq_byte = seq.to_bytes(1, 'big')
    data_to_check = seq_byte + message_bytes
    
    # Calculamos el CRC
    crc = crc16_ccitt(data_to_check)
    
    # Convertimos el CRC (int de 16 bits) a 2 bytes
    crc_bytes = crc.to_bytes(2, 'big')
    
    # Formato final del paquete: [SEQ: 1 byte] [CRC: 2 bytes] [PAYLOAD: n bytes]
    packet = seq_byte + crc_bytes + message_bytes

    # 2. Bucle de reintentos
    retries = 0
    while retries < MAX_RETRIES:
        print(f"[Cliente] Enviando Paquete {seq} (Intento {retries + 1}/{MAX_RETRIES})...")
        sock.sendto(packet, server_addr)
        
        # 3. Esperar respuesta (con timeout)
        try:
            # Esperamos una respuesta (el socket ya tiene timeout)
            response_packet, _ = sock.recvfrom(1024)
            response = response_packet.decode('utf-8')
            
            # 4. Procesar respuesta
            expected_ack = f"ACK {seq}"
            
            if response == expected_ack:
                # ¡Éxito!
                print(f"[Cliente] Recibido ACK {seq}. Envío exitoso.")
                return True
            
            elif response == f"NACK {seq}":
                # El servidor recibió el paquete pero estaba corrupto. Reenviamos.
                print(f"[Cliente] Recibido NACK {seq}. Reintentando...")
            
            else:
                # Respuesta inesperada (ej: ACK de un paquete anterior)
                print(f"[Cliente] Respuesta inválida: '{response}'. Ignorando y esperando...")
                # Nota: En un caso real, si es un ACK viejo, no deberíamos retransmitir.
                # Pero para este ejercicio, esperamos el ACK correcto o un timeout.
            
        except socket.timeout:
            # Se termino el tiempo de espera.
            print(f"[Cliente] Timeout esperando respuesta para Paquete {seq}. Reintentando...")
            
        # Si llegamos aca, fue un NACK o un TIMEOUT. Incrementamos reintentos.
        retries += 1

    # Si salimos del bucle, nos quedamos sin reintentos
    print(f"[Cliente] Falló el envío del Paquete {seq} después de {MAX_RETRIES} intentos.")
    return False


# ------------------ PROGRAMA PRINCIPAL ------------------
def main():
    print(f"[Cliente] Comunicándose con {SERVER_HOST}:{SERVER_PORT}")

    # --- TODO: crear socket UDP y establecer timeout ---
    # Usamos 'with' para que se cierre solo
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        # Establecemos el timeout para las operaciones de recepción (recvfrom)
        sock.settimeout(TIMEOUT_S)
        server_addr = (SERVER_HOST, SERVER_PORT)

        seq = 0  # número de secuencia (0/1)

        while True:
            # --- TODO: pedir mensaje al usuario ---
            message = input("\nIngrese un mensaje (o 'exit' para salir): ")
            
            # --- TODO: si el mensaje está vacío, terminar ---
            if message.lower() == 'exit':
                print("[Cliente] Saliendo.")
                break
            
            if not message: # Si solo presiona Enter, vuelve a pedir
                continue
            
            # --- TODO: llamar a send_with_retries() ---
            success = send_with_retries(sock, server_addr, seq, message)
            
            # --- TODO: alternar número de secuencia si el envío fue exitoso ---
            if success:
                # Solo cambiamos el número de secuencia si recibimos el ACK
                
                seq = 1 - seq # Alterna entre 0 y 1 (0 -> 1, 1 -> 0)

if __name__ == "__main__":
    main()