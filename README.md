# Proyecto Chat: Aplicación Cliente-Servidor Multihilo en Python

Esta es una aplicación de chat profesional, basada en sockets, con una interfaz gráfica (GUI) construida en `tkinter`. Soporta múltiples usuarios simultáneos y guarda un pequeño historial de mensajes para nuevos usuarios.

## Requisitos

- Python 3.x instalado en el sistema operativo. (No requiere librerías adicionales externas, ya que utiliza `socket`, `threading` y `tkinter` que son nativos de Python).

## ¿Cómo funciona? (La respuesta a si otras personas pueden usarlo)

**Sí, absolutamente.** Cualquier persona que descargue este código puede usarlo. El sistema funciona en un modelo **Cliente-Servidor**. Esto significa que **UNA persona** debe hacer de anfitrión (iniciar el servidor) y **las demás personas** se conectan a ese anfitrión mediante la aplicación Cliente. 

La aplicación permite que 2 o más personas interactúen al mismo tiempo sin esperar turnos.

## Instrucciones de Uso

### 1. Pruebas Locales (En la misma computadora o red WiFi)

Si tú y tu grupo están practicando juntos en un laboratorio de red local, o si solo quieres probarlo en tu propia PC:

1. **Iniciar el Servidor:**
   Abre una terminal/consola en esta carpeta y ejecuta:
   ```bash
   python servidor.py
   ```
   El servidor quedará "Escuchando...".

2. **Iniciar Clientes:**
   Abre otras terminales y ejecuta el cliente:
   ```bash
   python cliente.py
   ```
   - Pedirá un Nombre de Usuario.
   - Pedirá la **IP del Servidor**. Si estás probando en tu misma máquina, déjalo en blanco y presiona `Enter` (usará `127.0.0.1` o `localhost`).
   - Si están en la misma red WiFi, el que corre el servidor debe buscar su IP local (usando `ipconfig` en Windows) y los clientes deben ingresar esa IP.

### 2. Uso Remoto a Distancia (A través de Internet)

Para que amigos en **otras ciudades** puedan conectarse, no basta con usar tu IP local. Los routers bloquean las conexiones externas por seguridad. Tienes tres opciones para que se conecten a ti:

#### Opción A: Usar Radmin VPN o Hamachi (Recomendado y Fácil)
1. Tanto tú (servidor) como tus amigos (clientes) instalan [Radmin VPN](https://www.radmin-vpn.com/es/) o ZeroTier.
2. Creas una red virtual y ellos se unen.
3. Radmin te dará una nueva IP virtual (ej. `26.x.x.x`).
4. Inicias `servidor.py`.
5. Tus amigos inician `cliente.py` e introducen esa IP virtual (la de `26.x.x.x`). ¡Listo!

#### Opción B: Usar Ngrok (Para desarrolladores)
Si tú (el anfitrión) usas Ngrok, puedes exponer tu puerto local al internet.
1. Descargas y ejecutas ngrok: `ngrok tcp 8000`
2. Ngrok te dará una dirección pública (ej. `0.tcp.ngrok.io:12345`).
3. En el código de `cliente.py` tus amigos deberán poner la IP correspondiente a ese dominio (pueden usar `ping 0.tcp.ngrok.io` para sacar la IP) y cambiar el puerto 8000 por el puerto `12345`.
*(Nota: Para evitar complicaciones con puertos en Ngrok, la opción A es mejor para chats de sockets puros).*

#### Opción C: Port Forwarding (Apertura de Puertos)
Entras a la configuración de tu router doméstico y abres el puerto `8000 TCP` apuntando a tu IP local. Luego le das tu "IP Pública" (la puedes ver en `cualesmiip.com`) a tus amigos.

## Estructura del Código
- `servidor.py`: Maneja las conexiones usando hilos (`threading`), recibe mensajes de un cliente y los transmite (`broadcast`) a todos los demás. Mantiene un buffer de 50 mensajes.
- `cliente.py`: Contiene la Interfaz Gráfica (`tkinter`) y corre un hilo en segundo plano que escucha perpetuamente el socket para imprimir mensajes en pantalla.
