# 💬 Proyecto de Chat Avanzado con Sockets (Python)

Este es un proyecto universitario de redes (laboratorio) que demuestra cómo construir una aplicación de chat Cliente-Servidor utilizando **Sockets puros (TCP)** en Python.

A diferencia de un chat básico de texto, este proyecto implementa **envío de imágenes** empaquetando datos en formato JSON y gestionando la red mediante "Message Framing" (control de tamaño de paquetes) e Hilos (`threading`) para lograr simultaneidad (enviar y recibir al mismo tiempo sin esperas).

## ✨ Características
- Chat en tiempo real multihilo (múltiples usuarios a la vez).
- Interfaz gráfica moderna y limpia (construida con `tkinter`).
- **Envío de imágenes adjuntas** (comprimidas en Base64 para viajar por la red).
- Historial de chat que se envía automáticamente a los nuevos usuarios que se conectan tarde.

---

## 🚀 Requisitos e Instalación

Para ejecutar este proyecto, solo necesitas Python instalado en tu computadora y la librería de procesamiento de imágenes.

1. Abre tu terminal o consola.
2. Instala la librería necesaria ejecutando:
   ```bash
   pip install Pillow
   ```

---

## 📖 Guía de Uso Local (En tu misma computadora o WiFi)

Para probarlo rápido en tu casa sin salir a internet:

1. **Inicia el Servidor:**
   Abre una terminal en esta carpeta y ejecuta:
   ```bash
   python servidor.py
   ```
   *(Deja esta ventana abierta, es el motor central del chat).*

2. **Inicia el Cliente:**
   Abre otra terminal y ejecuta:
   ```bash
   python cliente.py
   ```
   - La aplicación te pedirá tu "Nombre de Perfil".
   - Luego te pedirá la **IP del Servidor**. Si estás probando en tu misma computadora, **déjalo en blanco** y presiona Enter. (Por defecto usará la conexión local `127.0.0.1`).
   - *Nota: ¡No tienes que modificar el código fuente para conectarte! La propia interfaz gráfica te pedirá que escribas la IP a la que te quieres conectar.*

---

## 🌍 Guía de Uso a Distancia (A través de Internet)

Si quieres chatear con amigos en otras ciudades, la persona que ejecuta el `servidor.py` (el anfitrión) tiene dos opciones para abrir su conexión al mundo:

### Opción 1: Usando una VPN Virtual (Recomendado y Gratis)
Es la forma más sencilla para proyectos estudiantiles.
1. El anfitrión y los clientes descargan [Radmin VPN](https://www.radmin-vpn.com/es/) o Hamachi.
2. El anfitrión crea una red con nombre y contraseña, y los clientes se unen a ella.
3. Radmin le asignará al anfitrión una IP virtual (ejemplo: `26.15.20.100`).
4. El anfitrión ejecuta `python servidor.py`.
5. Los clientes ejecutan `python cliente.py` y cuando les pida la IP del servidor, escriben esa IP virtual (`26.15.20.100`). ¡Y listo!

### Opción 2: Usando Ngrok (Requiere permisos/tarjeta)
Si no quieres que tus amigos descarguen Radmin, tú (el anfitrión) puedes usar Ngrok para crear un túnel.
1. Descarga Ngrok y regístrate en su web. 
   > **Nota Importante:** Ngrok ahora exige vincular una tarjeta de crédito/débito en tu cuenta para usar sus túneles TCP como medida antispam (no te cobran, pero piden el permiso por seguridad).
2. Abre la terminal, loguéate con tu token de la web, y ejecuta:
   ```bash
   ngrok tcp 8000
   ```
3. Ngrok te dará una dirección pública (ejemplo: `2.tcp.ngrok.io:14567`).
4. Tus amigos ejecutan `cliente.py` y escriben exactamente esa dirección cuando se las pida.
