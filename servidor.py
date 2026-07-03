import socket
import threading
import json

HOST = '0.0.0.0'
PORT = 8000

clientes_conectados = []
historial_mensajes = []
MAX_HISTORIAL = 20 # Reducido para no saturar RAM con imágenes

def recv_all(conn, length):
    """ Función auxiliar para recibir exactamente 'length' bytes. """
    data = b''
    while len(data) < length:
        packet = conn.recv(length - len(data))
        if not packet:
            return None
        data += packet
    return data

def empaquetar_mensaje(diccionario):
    """ Convierte un diccionario a JSON en bytes y le añade cabecera de 10 bytes con su tamaño. """
    json_bytes = json.dumps(diccionario).encode('utf-8')
    cabecera = str(len(json_bytes)).zfill(10).encode('utf-8')
    return cabecera + json_bytes

def recibir_mensaje(conn):
    """ Lee la cabecera de 10 bytes y luego el mensaje completo. """
    cabecera = recv_all(conn, 10)
    if not cabecera:
        return None
    try:
        tamano = int(cabecera.decode('utf-8'))
        datos = recv_all(conn, tamano)
        return cabecera + datos # Retornamos el paquete completo crudo para retransmitir fácil
    except ValueError:
        return None

def manejar_cliente(conn, addr):
    print(f"[NUEVA CONEXIÓN] {addr} conectado.")
    nombre_usuario = "Desconocido"
    
    try:
        # El primer paquete debe ser el de login
        paquete = recibir_mensaje(conn)
        if paquete:
            tamano = int(paquete[:10].decode('utf-8'))
            datos_json = json.loads(paquete[10:].decode('utf-8'))
            if datos_json.get("tipo") == "login":
                nombre_usuario = datos_json.get("usuario")
        
        clientes_conectados.append((conn, nombre_usuario))
        
        # Enviar historial al nuevo cliente
        if historial_mensajes:
            conn.sendall(empaquetar_mensaje({"tipo": "sistema", "contenido": "Cargando historial..."}))
            for msg_crudo in historial_mensajes:
                conn.sendall(msg_crudo)
        
        # Avisar a todos que entró
        msg_bienvenida = empaquetar_mensaje({"tipo": "sistema", "contenido": f"{nombre_usuario} se ha unido al chat!"})
        difundir(msg_bienvenida, conn)
        print(f"[SISTEMA] {nombre_usuario} se unió.")

        while True:
            # Recibir paquete completo
            paquete = recibir_mensaje(conn)
            if not paquete:
                break
            
            # Guardar en historial (en su forma cruda empaquetada)
            guardar_en_historial(paquete)
            # Retransmitir a todos
            difundir(paquete, conn)
            
    except Exception as e:
        print(f"[ERROR] {addr}: {e}")
    finally:
        for cliente in clientes_conectados:
            if cliente[0] == conn:
                clientes_conectados.remove(cliente)
                msg_despedida = empaquetar_mensaje({"tipo": "sistema", "contenido": f"{cliente[1]} ha abandonado el chat."})
                difundir(msg_despedida, None)
                print(f"[SISTEMA] {cliente[1]} salió.")
                break
        conn.close()

def difundir(paquete_crudo, conexion_origen):
    for cliente in clientes_conectados:
        conn = cliente[0]
        if conn != conexion_origen:
            try:
                conn.sendall(paquete_crudo)
            except:
                pass

def guardar_en_historial(paquete_crudo):
    historial_mensajes.append(paquete_crudo)
    if len(historial_mensajes) > MAX_HISTORIAL:
        historial_mensajes.pop(0)

def iniciar_servidor():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[ESCUCHANDO] Servidor avanzado escuchando en puerto {PORT}")
    
    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=manejar_cliente, args=(conn, addr))
        thread.start()

if __name__ == "__main__":
    iniciar_servidor()
