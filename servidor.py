import socket
import threading

# Configuración del servidor
HOST = '0.0.0.0' # Escucha en todas las interfaces de red para permitir conexiones externas
PORT = 8000

# Lista para mantener los clientes conectados y el historial
clientes_conectados = []
historial_mensajes = []
MAX_HISTORIAL = 50

def manejar_cliente(conn, addr):
    print(f"[NUEVA CONEXIÓN] {addr} conectado.")
    
    # Pedir nombre de usuario (el cliente debe enviarlo primero)
    try:
        nombre_usuario = conn.recv(1024).decode('utf-8')
        clientes_conectados.append((conn, nombre_usuario))
        
        # Enviar historial al nuevo cliente
        if historial_mensajes:
            conn.send("[SERVIDOR] Cargando historial...\n".encode('utf-8'))
            for msg in historial_mensajes:
                conn.send((msg + "\n").encode('utf-8'))
        
        mensaje_bienvenida = f"[SERVIDOR] {nombre_usuario} se ha unido al chat!"
        print(mensaje_bienvenida)
        difundir(mensaje_bienvenida, conn)

        while True:
            # Recibir mensaje
            msg = conn.recv(1024).decode('utf-8')
            if not msg: # Si el cliente se desconecta (envía vacío)
                break
            
            mensaje_formateado = f"{nombre_usuario}: {msg}"
            print(mensaje_formateado)
            guardar_en_historial(mensaje_formateado)
            difundir(mensaje_formateado, conn)
            
    except Exception as e:
        print(f"[ERROR] Problema con el cliente {addr}: {e}")
    finally:
        # Limpieza cuando el cliente se desconecta
        for cliente in clientes_conectados:
            if cliente[0] == conn:
                clientes_conectados.remove(cliente)
                mensaje_despedida = f"[SERVIDOR] {cliente[1]} ha abandonado el chat."
                print(mensaje_despedida)
                difundir(mensaje_despedida, None)
                break
        conn.close()

def difundir(mensaje, conexion_origen):
    # Enviar el mensaje a todos los clientes excepto al que lo originó
    for cliente in clientes_conectados:
        conn = cliente[0]
        if conn != conexion_origen:
            try:
                conn.send(mensaje.encode('utf-8'))
            except:
                pass

def guardar_en_historial(mensaje):
    historial_mensajes.append(mensaje)
    if len(historial_mensajes) > MAX_HISTORIAL:
        historial_mensajes.pop(0)

def iniciar_servidor():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Permite reutilizar el puerto rápidamente si el servidor se reinicia
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    server.bind((HOST, PORT))
    server.listen()
    print(f"[ESCUCHANDO] Servidor escuchando en puerto {PORT} (todas las interfaces)")
    
    while True:
        conn, addr = server.accept()
        # Crear un nuevo hilo para manejar a este cliente específico
        thread = threading.Thread(target=manejar_cliente, args=(conn, addr))
        thread.start()
        print(f"[CONEXIONES ACTIVAS] {threading.active_count() - 1}")

if __name__ == "__main__":
    print("[INICIANDO] El servidor está iniciando...")
    iniciar_servidor()
