import socket
import threading
import tkinter as tk
from tkinter import simpledialog, messagebox

# Configuración visual (Modo Oscuro Profesional)
COLOR_FONDO = "#1e1e1e"
COLOR_TEXTO = "#d4d4d4"
COLOR_BARRA_INFERIOR = "#2d2d2d"
COLOR_BOTON = "#0e639c"
COLOR_BOTON_TEXTO = "#ffffff"
COLOR_SERVIDOR = "#4ec9b0" # Color para los mensajes del servidor
FUENTE_PRINCIPAL = ("Segoe UI", 11)
FUENTE_BOTON = ("Segoe UI", 10, "bold")

class ChatCliente:
    def __init__(self):
        # 1. Ventana de Configuración Inicial (Login)
        self.login_window = tk.Tk()
        self.login_window.withdraw() # Ocultar mientras usamos simpledialog

        self.usuario = simpledialog.askstring("Nombre de Usuario", "Elige tu nombre de usuario para el chat:", parent=self.login_window)
        if not self.usuario:
            return

        direccion = simpledialog.askstring("Servidor", "Dirección del Servidor (ej. IP:PUERTO o deja en blanco para local):", parent=self.login_window)
        if not direccion:
            self.ip_servidor = '127.0.0.1'
            self.puerto_servidor = 8000
        else:
            # Soporta formato "IP" (usa puerto por defecto 8000) o "IP:PUERTO" (para Ngrok)
            partes = direccion.split(':')
            self.ip_servidor = partes[0]
            self.puerto_servidor = int(partes[1]) if len(partes) > 1 else 8000

        self.login_window.destroy() # Destruir ventana temporal

        # 2. Conectar al socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.sock.connect((self.ip_servidor, self.puerto_servidor))
            # Enviar el nombre de usuario inmediatamente después de conectar
            self.sock.send(self.usuario.encode('utf-8'))
        except Exception as e:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Error de Conexión", f"No se pudo conectar al servidor en {self.ip_servidor}:{self.puerto_servidor}\n\nDetalle: {e}")
            return

        # 3. Construir la Interfaz Gráfica Principal
        self.gui_done = False
        self.crear_interfaz()

        # 4. Iniciar hilo para recibir mensajes
        self.running = True
        recibir_thread = threading.Thread(target=self.recibir_mensajes)
        recibir_thread.start()

        # 5. Iniciar el loop principal de Tkinter
        self.win.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)
        self.win.mainloop()

    def crear_interfaz(self):
        self.win = tk.Tk()
        self.win.title(f"Chat - {self.usuario} (Conectado a {self.ip_servidor})")
        self.win.geometry("600x700")
        self.win.configure(bg=COLOR_FONDO)

        # Área de mensajes (ScrollText)
        self.text_area = tk.Text(self.win, bg=COLOR_FONDO, fg=COLOR_TEXTO, font=FUENTE_PRINCIPAL, 
                                 padx=15, pady=15, state='disabled', wrap='word', borderwidth=0)
        self.text_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Tags de color para diferenciar mensajes
        self.text_area.tag_config("servidor", foreground=COLOR_SERVIDOR, font=("Segoe UI", 11, "italic"))
        self.text_area.tag_config("yo", foreground="#9cdcfe") # Color para mensajes propios
        self.text_area.tag_config("otros", foreground="#ce9178") # Color para mensajes de otros

        # Frame inferior para entrada y botón
        bottom_frame = tk.Frame(self.win, bg=COLOR_BARRA_INFERIOR, pady=15, padx=15)
        bottom_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.input_area = tk.Entry(bottom_frame, bg="#3c3c3c", fg=COLOR_TEXTO, font=FUENTE_PRINCIPAL, 
                                   insertbackground=COLOR_TEXTO, borderwidth=1, relief=tk.FLAT)
        self.input_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10), ipady=5)
        self.input_area.bind("<Return>", self.enviar_mensaje) # Enviar con tecla Enter

        send_button = tk.Button(bottom_frame, text="Enviar", bg=COLOR_BOTON, fg=COLOR_BOTON_TEXTO, 
                                font=FUENTE_BOTON, command=self.enviar_mensaje, relief=tk.FLAT, 
                                activebackground="#0b4a75", activeforeground=COLOR_BOTON_TEXTO, cursor="hand2", padx=15)
        send_button.pack(side=tk.RIGHT)

        self.gui_done = True

    def escribir_en_chat(self, mensaje, tag="otros"):
        if self.gui_done:
            self.text_area.config(state='normal')
            self.text_area.insert('end', mensaje + '\n', tag)
            self.text_area.yview('end') # Auto-scroll al final
            self.text_area.config(state='disabled')

    def enviar_mensaje(self, event=None):
        mensaje = self.input_area.get()
        if mensaje.strip(): # No enviar mensajes vacíos
            try:
                # Escribir mi propio mensaje en la pantalla
                self.escribir_en_chat(f"Tú: {mensaje}", "yo")
                # Enviar al servidor
                self.sock.send(mensaje.encode('utf-8'))
                self.input_area.delete(0, 'end')
            except Exception as e:
                self.escribir_en_chat(f"[Error al enviar]: {e}", "servidor")

    def recibir_mensajes(self):
        while self.running:
            try:
                mensaje = self.sock.recv(1024).decode('utf-8')
                if not mensaje: # Servidor cerró conexión
                    break
                
                # Identificar si es un mensaje del servidor
                if mensaje.startswith("[SERVIDOR]"):
                    self.escribir_en_chat(mensaje.strip(), "servidor")
                else:
                    self.escribir_en_chat(mensaje.strip(), "otros")
                    
            except ConnectionAbortedError:
                break
            except Exception as e:
                if self.running:
                    print("Error recibiendo mensaje:", e)
                break
        
        # Si sale del bucle, se desconectó
        if self.running:
            self.escribir_en_chat("[SERVIDOR] Desconectado del servidor.", "servidor")
            self.sock.close()

    def cerrar_aplicacion(self):
        self.running = False
        try:
            self.sock.close()
        except:
            pass
        self.win.destroy()
        exit(0)

if __name__ == "__main__":
    ChatCliente()
