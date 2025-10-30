Universidad Nacional de Pilar

Materia: Redes de Datos

Año: 2025

Docente: Mariana Gil

Trabajo Práctico Integrador

Tema: Comunicación confiable con CRC y retransmisión

--- Contexto ---

En toda red de datos, los mensajes que viajan por el medio físico pueden sufrir errores (ruido, interferencias, colisiones). Para garantizar que la información llegue correctamente, los protocolos de comunicación implementan mecanismos de detección y corrección de errores, como el CRC (Cyclic Redundancy Check) y la retransmisión automática cuando hay errores.
En este trabajo práctico los alumnos simularán un canal de comunicación entre un emisor y un receptor que se comuniquen usando sockets UDP en Python, aplicando detección de errores con CRC-16 y retransmisión hasta que el mensaje llegue correctamente.

--- Objetivos ---

Comprender el concepto de transmisión confiable y detección de errores.
Implementar el cálculo y la verificación de un CRC sobre los datos transmitidos.
Utilizar la librería socket de Python para la comunicación cliente-servidor.
Aplicar la lógica de ACK/NACK y retransmisión.
Simular fallas o corrupción de datos.

--- Descripción general ---

Se deben desarrollar dos programas: un servidor (receptor) y un cliente (emisor). El servidor escucha mensajes, simula errores, calcula el CRC y responde ACK o NACK. El cliente envía mensajes, calcula CRC y retransmite si hay error o timeout.

--- Requerimientos mínimos ---

Comunicación mediante UDP.

CRC calculado en el lado emisor y receptor.

Estructura del mensaje: <nro_secuencia>|<mensaje>|<crc_hex>.

Uso de ACK/NACK para confirmación.

Retransmisión automática si hay error o timeout.

Simulación de errores en el servidor.

Número de secuencia alternante (0/1) para evitar duplicados.

--- Guía de resolución ---
1. Crear el servidor: usar socket UDP, recibir datos, simular errores, calcular CRC y responder ACK/NACK.
2. Crear el cliente: enviar mensajes, calcular CRC, esperar respuesta, retransmitir si hay error o timeout.
3. Probar la comunicación: ejecutar server.py y client.py en terminales separadas y observar los mensajes ACK/NACK.
