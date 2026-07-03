import socket
import threading
import tkinter as tk
from tkinter import simpledialog, messagebox

# Configuración visual (Tema Claro / Redes Sociales)
COLOR_FONDO = "#f3ebf5" # Morado muy clarito
COLOR_FONDO_ENTRADA = "#ffffff"
COLOR_TEXTO_ENTRADA = "#8a5b9b"
COLOR_BURBUJA_MIA = "#ba55d3" # Orquídea / morado rosado
COLOR_TEXTO_MIO = "#ffffff"
COLOR_BURBUJA_OTRO = "#ffffff"
COLOR_TEXTO_OTRO = "#333333"
COLOR_SISTEMA = "#a9a9a9"
FUENTE_PRINCIPAL = ("Segoe UI", 11)
FUENTE_TITULO = ("Segoe UI", 14, "bold")

class ChatCliente:
    def __init__(self):
        # 1. Ventana de Configuración Inicial (Login)
        self.login_window = tk.Tk()
        self.login_window.withdraw()

        self.usuario = simpledialog.askstring("Perfil", "Tu nombre:", parent=self.login_window)
        if not self.usuario:
            return

        direccion = simpledialog.askstring("Servidor", "IP del Servidor (deja en blanco para local):", parent=self.login_window)
        if not direccion:
            self.ip_servidor = '127.0.0.1'
            self.puerto_servidor = 8000
        else:
            partes = direccion.split(':')
            self.ip_servidor = partes[0]
            self.puerto_servidor = int(partes[1]) if len(partes) > 1 else 8000

        self.login_window.destroy()

        # 2. Conectar al socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.sock.connect((self.ip_servidor, self.puerto_servidor))
            self.sock.send(self.usuario.encode('utf-8'))
        except Exception as e:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Error", f"No se pudo conectar.\n{e}")
            return

        # 3. Construir la Interfaz Gráfica
        self.gui_done = False
        self.crear_interfaz()

        # 4. Iniciar hilo
        self.running = True
        recibir_thread = threading.Thread(target=self.recibir_mensajes)
        recibir_thread.start()

        # 5. Loop principal
        self.win.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)
        self.win.mainloop()

    def crear_interfaz(self):
        self.win = tk.Tk()
        self.win.title("Chat")
        self.win.geometry("500x700")
        self.win.configure(bg=COLOR_FONDO)

        # Header (Top Bar)
        header = tk.Frame(self.win, bg=COLOR_FONDO, pady=15)
        header.pack(fill=tk.X)
        lbl_nombre = tk.Label(header, text="  " + self.usuario, font=FUENTE_TITULO, bg=COLOR_FONDO, fg="#333333")
        lbl_nombre.pack(side=tk.LEFT, padx=10)
        lbl_estado = tk.Label(header, text="En línea ahora ✨", font=("Segoe UI", 9), bg=COLOR_FONDO, fg="#a37bbd")
        lbl_estado.pack(side=tk.LEFT, pady=(5,0))

        # Área de mensajes
        self.text_area = tk.Text(self.win, bg=COLOR_FONDO, fg="#333333", font=FUENTE_PRINCIPAL, 
                                 padx=20, pady=10, state='disabled', wrap='word', borderwidth=0, highlightthickness=0)
        self.text_area.pack(fill=tk.BOTH, expand=True)
        
        # Tags de justificación y color (Simulando burbujas)
        # Mis mensajes se alinean a la derecha y tienen color morado
        self.text_area.tag_configure("yo", justify='right', foreground=COLOR_BURBUJA_MIA, font=("Segoe UI", 12, "bold"))
        # Mensajes de otros se alinean a la izquierda y tienen fondo blanco
        self.text_area.tag_configure("otros", justify='left', foreground=COLOR_TEXTO_OTRO, background=COLOR_BURBUJA_OTRO)
        self.text_area.tag_configure("espacio", font=("Segoe UI", 4)) # Para dar margen entre mensajes
        self.text_area.tag_configure("servidor", justify='center', foreground=COLOR_SISTEMA, font=("Segoe UI", 9, "italic"))
        
        # Frame inferior
        bottom_frame = tk.Frame(self.win, bg=COLOR_FONDO, pady=20, padx=20)
        bottom_frame.pack(fill=tk.X, side=tk.BOTTOM)

        # Contenedor de entrada (simula borde redondeado)
        input_container = tk.Frame(bottom_frame, bg=COLOR_FONDO_ENTRADA, padx=20, pady=15)
        input_container.pack(fill=tk.X, expand=True, side=tk.LEFT)

        self.input_area = tk.Entry(input_container, bg=COLOR_FONDO_ENTRADA, fg=COLOR_TEXTO_ENTRADA, font=FUENTE_PRINCIPAL, 
                                   insertbackground=COLOR_TEXTO_ENTRADA, borderwidth=0, highlightthickness=0)
        self.input_area.pack(fill=tk.BOTH, expand=True)
        self.input_area.bind("<Return>", self.enviar_mensaje)
        self.input_area.insert(0, "Escribe algo bonito... ✨")
        self.input_area.bind("<FocusIn>", self.limpiar_placeholder)

        self.gui_done = True

    def limpiar_placeholder(self, event):
        if self.input_area.get() == "Escribe algo bonito... ✨":
            self.input_area.delete(0, 'end')

    def escribir_en_chat(self, mensaje, tag="otros"):
        if self.gui_done:
            self.text_area.config(state='normal')
            
            # Dar un pequeño espacio antes del mensaje
            self.text_area.insert('end', "\n\n", "espacio")
            
            if tag == "yo":
                # Agregar el mensaje alineado a la derecha
                self.text_area.insert('end', mensaje, tag)
            elif tag == "otros":
                # Agregar el mensaje alineado a la izquierda con fondo blanco (simulando burbuja)
                self.text_area.insert('end', f"  {mensaje}  ", tag)
            else:
                self.text_area.insert('end', mensaje, tag)
                
            self.text_area.yview('end')
            self.text_area.config(state='disabled')

    def enviar_mensaje(self, event=None):
        mensaje = self.input_area.get()
        if mensaje.strip() and mensaje != "Escribe algo bonito... ✨":
            try:
                self.escribir_en_chat(mensaje, "yo")
                self.sock.send(mensaje.encode('utf-8'))
                self.input_area.delete(0, 'end')
            except Exception as e:
                self.escribir_en_chat(f"[Error]: {e}", "servidor")

    def recibir_mensajes(self):
        while self.running:
            try:
                mensaje = self.sock.recv(1024).decode('utf-8')
                if not mensaje:
                    break
                
                if mensaje.startswith("[SERVIDOR]"):
                    self.escribir_en_chat(mensaje.strip(), "servidor")
                else:
                    self.escribir_en_chat(mensaje.strip(), "otros")
                    
            except:
                break
        
        if self.running:
            self.escribir_en_chat("[Desconectado]", "servidor")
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
