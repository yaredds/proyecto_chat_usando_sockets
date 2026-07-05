import socket
import threading
import json
import base64
import tkinter as tk
from tkinter import simpledialog, messagebox, filedialog
from PIL import Image, ImageTk
import io

# Configuración visual (Tema Claro / Redes Sociales)
COLOR_FONDO = "#f3ebf5" 
COLOR_FONDO_ENTRADA = "#ffffff"
COLOR_TEXTO_ENTRADA = "#8a5b9b"
COLOR_BURBUJA_MIA = "#ba55d3" 
COLOR_TEXTO_MIO = "#ffffff"
COLOR_BURBUJA_OTRO = "#ffffff"
COLOR_TEXTO_OTRO = "#333333"
COLOR_SISTEMA = "#a9a9a9"
FUENTE_PRINCIPAL = ("Segoe UI", 11)
FUENTE_TITULO = ("Segoe UI", 14, "bold")

class ChatCliente:
    def __init__(self):
        self.login_window = tk.Tk()
        try:
            icono = tk.PhotoImage(file='logo.png')
            self.login_window.iconphoto(False, icono)
        except:
            pass
        self.login_window.withdraw()

        self.usuario = simpledialog.askstring("Perfil", "Tu nombre:", parent=self.login_window)
        if not self.usuario:
            return

        direccion = simpledialog.askstring("Servidor", "IP del Servidor en tu red WiFi (deja en blanco si es en tu misma PC):", parent=self.login_window)
        if not direccion:
            self.ip_servidor = '127.0.0.1'
            self.puerto_servidor = 8000
        else:
            partes = direccion.split(':')
            self.ip_servidor = partes[0]
            self.puerto_servidor = int(partes[1]) if len(partes) > 1 else 8000

        self.login_window.destroy()
        
        self.imagenes_referencia = [] # Tkinter necesita mantener referencia a las imágenes mostradas

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.sock.connect((self.ip_servidor, self.puerto_servidor))
            # Enviar login en el nuevo formato JSON
            self.enviar_paquete({"tipo": "login", "usuario": self.usuario})
        except Exception as e:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Error", f"No se pudo conectar.\n{e}")
            return

        self.gui_done = False
        self.crear_interfaz()

        self.running = True
        recibir_thread = threading.Thread(target=self.recibir_mensajes)
        recibir_thread.start()

        self.win.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)
        self.win.mainloop()

    def enviar_paquete(self, diccionario):
        """ Empaqueta a JSON y envía con cabecera de 10 bytes """
        json_bytes = json.dumps(diccionario).encode('utf-8')
        cabecera = str(len(json_bytes)).zfill(10).encode('utf-8')
        self.sock.sendall(cabecera + json_bytes)

    def recv_all(self, length):
        data = b''
        while len(data) < length:
            packet = self.sock.recv(length - len(data))
            if not packet: return None
            data += packet
        return data

    def recibir_paquete(self):
        cabecera = self.recv_all(10)
        if not cabecera: return None
        tamano = int(cabecera.decode('utf-8'))
        datos = self.recv_all(tamano)
        return json.loads(datos.decode('utf-8'))

    def crear_interfaz(self):
        self.win = tk.Tk()
        self.win.title("Chat Avanzado con Imágenes")
        try:
            icono = tk.PhotoImage(file='logo.png')
            self.win.iconphoto(False, icono)
        except:
            pass
        self.win.geometry("500x700")
        self.win.configure(bg=COLOR_FONDO)

        header = tk.Frame(self.win, bg=COLOR_FONDO, pady=15)
        header.pack(fill=tk.X)
        lbl_nombre = tk.Label(header, text="  " + self.usuario, font=FUENTE_TITULO, bg=COLOR_FONDO, fg="#333333")
        lbl_nombre.pack(side=tk.LEFT, padx=10)
        lbl_estado = tk.Label(header, text="En línea ahora ✨", font=("Segoe UI", 9), bg=COLOR_FONDO, fg="#a37bbd")
        lbl_estado.pack(side=tk.LEFT, pady=(5,0))

        self.text_area = tk.Text(self.win, bg=COLOR_FONDO, fg="#333333", font=FUENTE_PRINCIPAL, 
                                 padx=20, pady=10, state='disabled', wrap='word', borderwidth=0, highlightthickness=0)
        self.text_area.pack(fill=tk.BOTH, expand=True)
        
        self.text_area.tag_configure("yo", justify='right', foreground=COLOR_BURBUJA_MIA, font=("Segoe UI", 12, "bold"))
        self.text_area.tag_configure("otros_nombre", justify='left', foreground="#a37bbd", font=("Segoe UI", 9, "bold"))
        self.text_area.tag_configure("otros", justify='left', foreground=COLOR_TEXTO_OTRO, background=COLOR_BURBUJA_OTRO)
        self.text_area.tag_configure("espacio", font=("Segoe UI", 4)) 
        self.text_area.tag_configure("servidor", justify='center', foreground=COLOR_SISTEMA, font=("Segoe UI", 9, "italic"))
        
        bottom_frame = tk.Frame(self.win, bg=COLOR_FONDO, pady=20, padx=20)
        bottom_frame.pack(fill=tk.X, side=tk.BOTTOM)

        btn_adjuntar = tk.Button(bottom_frame, text="📎", font=("Segoe UI", 16), bg=COLOR_FONDO, fg=COLOR_TEXTO_ENTRADA, 
                                 borderwidth=0, cursor="hand2", command=self.adjuntar_imagen)
        btn_adjuntar.pack(side=tk.LEFT, padx=(0, 10))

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

    def adjuntar_imagen(self):
        ruta = filedialog.askopenfilename(title="Seleccionar Imagen", filetypes=[("Imágenes", "*.jpg *.jpeg *.png")])
        if not ruta: return
        
        try:
            # 1. Abrir imagen y redimensionarla
            img = Image.open(ruta)
            img.thumbnail((250, 250)) # Máximo 250px para no saturar el chat
            
            # 2. Convertir a bytes
            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            bytes_imagen = buffer.getvalue()
            
            # 3. Convertir a Base64 para enviarlo seguro como texto JSON
            base64_img = base64.b64encode(bytes_imagen).decode('utf-8')
            
            # Mostrar mi imagen en pantalla
            self.mostrar_imagen_chat(img, "yo", self.usuario)
            
            # Enviar al servidor
            self.enviar_paquete({"tipo": "imagen", "usuario": self.usuario, "contenido": base64_img})
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")

    def mostrar_imagen_chat(self, pil_image, tag_alineacion, nombre_usuario):
        if not self.gui_done: return
        self.text_area.config(state='normal')
        self.text_area.insert('end', "\n\n", "espacio")
        
        # Convertir a PhotoImage
        tk_img = ImageTk.PhotoImage(pil_image)
        self.imagenes_referencia.append(tk_img) # Guardar referencia para que Tkinter no lo borre
        
        if tag_alineacion == "yo":
            # Insertar un espacio invisible con el tag 'yo' fuerza a que la línea se alinee a la derecha
            self.text_area.insert('end', " ", "yo")
            self.text_area.image_create('end', image=tk_img, padx=5, pady=5)
        else:
            # Mostrar el nombre si no es mío
            self.text_area.insert('end', f"  {nombre_usuario}  \n", "otros_nombre")
            # Truco para darle fondo a la imagen (burbuja blanca)
            self.text_area.insert('end', "  ", "otros")
            self.text_area.image_create('end', image=tk_img, padx=5, pady=5)
            self.text_area.insert('end', "  ", "otros")
            
        self.text_area.yview('end')
        self.text_area.config(state='disabled')

    def escribir_en_chat(self, mensaje, tag="otros", nombre=None):
        if self.gui_done:
            self.text_area.config(state='normal')
            self.text_area.insert('end', "\n\n", "espacio")
            if tag == "yo":
                self.text_area.insert('end', mensaje, tag)
            elif tag == "otros":
                if nombre:
                    self.text_area.insert('end', f"  {nombre}  \n", "otros_nombre")
                self.text_area.insert('end', f"  {mensaje}  ", tag)
            else:
                self.text_area.insert('end', mensaje, tag)
                
            self.text_area.yview('end')
            self.text_area.config(state='disabled')

    def enviar_mensaje(self, event=None):
        mensaje = self.input_area.get()
        if mensaje.strip() and mensaje != "Escribe algo bonito... ✨":
            try:
                self.escribir_en_chat(f" {mensaje} ", "yo")
                self.enviar_paquete({"tipo": "texto", "usuario": self.usuario, "contenido": mensaje})
                self.input_area.delete(0, 'end')
            except Exception as e:
                self.escribir_en_chat(f"[Error]: {e}", "servidor")

    def recibir_mensajes(self):
        while self.running:
            try:
                paquete = self.recibir_paquete()
                if not paquete: break
                
                tipo = paquete.get("tipo")
                
                if tipo == "sistema":
                    self.escribir_en_chat(paquete["contenido"], "servidor")
                elif tipo == "texto":
                    self.escribir_en_chat(paquete["contenido"], "otros", paquete["usuario"])
                elif tipo == "imagen":
                    base64_str = paquete["contenido"]
                    bytes_img = base64.b64decode(base64_str)
                    img = Image.open(io.BytesIO(bytes_img))
                    self.mostrar_imagen_chat(img, "otros", paquete["usuario"])
                    
            except Exception as e:
                if self.running:
                    print("Error recibiendo:", e)
                break
        
        if self.running:
            self.escribir_en_chat("[Desconectado del servidor]", "servidor")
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
