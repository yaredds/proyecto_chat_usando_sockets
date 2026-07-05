# 💬 Proyecto de Chat Avanzado con Sockets (Python)

Este es un proyecto universitario de Sistemas Operativos (laboratorio) que demuestra cómo construir una aplicación de chat Cliente-Servidor utilizando **Sockets puros (TCP)** en Python para redes locales (LAN).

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

## 📖 Guía de Uso Local (En tu propia computadora)

Si quieres hacer pruebas tú solo en tu computadora sin usar otra PC:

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
   - Luego te pedirá la **IP del Servidor**. Como estás probando en tu misma computadora, **déjalo en blanco** y presiona Enter. (Por defecto usará la conexión local `127.0.0.1`).
   - Puedes abrir tantas ventanas de `cliente.py` como quieras en tu PC, todas se conectarán al mismo chat.

---

## 📡 Guía de Uso en Red Local (LAN / WiFi)

Si estás en el laboratorio de la universidad o en tu casa y quieres que **otras computadoras conectadas al mismo WiFi** entren a tu chat:

1. **En la computadora que será el Servidor (Anfitrión):**
   - Ejecuta `python servidor.py`.
   - Abre una terminal (CMD o PowerShell) y escribe el comando `ipconfig`.
   - Busca el número que dice **Dirección IPv4** (por ejemplo, `192.168.1.15`). Esa es tu IP en la red local.

2. **En las otras computadoras (Clientes):**
   - Descargan esta misma carpeta del proyecto.
   - Ejecutan `python cliente.py`.
   - Cuando la interfaz gráfica les pida la "IP del Servidor", **escriben la Dirección IPv4** que encontró el anfitrión (ej. `192.168.1.15`).

¡Y listo! Se comunicarán a través de los Sockets usando la red local sin necesidad de modificar ni una sola línea de código fuente.
