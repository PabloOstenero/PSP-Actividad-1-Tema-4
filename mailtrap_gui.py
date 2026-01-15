import tkinter as tk
from tkinter import scrolledtext
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import ssl

class MailtrapSenderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Envío SMTP/STARTTLS (Mailtrap / Sandbox)")
        self.root.geometry("950x650")
        
        # Configuración de la rejilla principal (Grid)
        self.root.columnconfigure(0, weight=3) # La columna izquierda es un poco más ancha
        self.root.columnconfigure(1, weight=2)
        self.root.rowconfigure(1, weight=1) # La fila del medio se expande

        # --- 1. Frame: Configuración SMTP (Arriba Izquierda) ---
        self.frame_config = tk.LabelFrame(self.root, text="Configuración SMTP", padx=10, pady=5)
        self.frame_config.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Fila 0: HOST y PORT
        tk.Label(self.frame_config, text="HOST").grid(row=0, column=0, sticky="w", pady=5)
        self.entry_host = tk.Entry(self.frame_config, width=30)
        self.entry_host.insert(0, "sandbox.smtp.mailtrap.io")
        self.entry_host.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self.frame_config, text="PORT").grid(row=0, column=2, sticky="w", pady=5, padx=(10, 0))
        self.entry_port = tk.Entry(self.frame_config, width=10)
        self.entry_port.insert(0, "2525")
        self.entry_port.grid(row=0, column=3, padx=5, pady=5)

        # Fila 1: USERNAME y PASSWORD
        tk.Label(self.frame_config, text="USERNAME").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_user = tk.Entry(self.frame_config, width=30)
        self.entry_user.insert(0, "7e647b660fb9b4") # Valor de la captura
        self.entry_user.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(self.frame_config, text="PASSWORD").grid(row=1, column=2, sticky="w", pady=5, padx=(10, 0))
        self.entry_pass = tk.Entry(self.frame_config, width=20, show="•")
        self.entry_pass.insert(0, "password123") # Placeholder
        self.entry_pass.grid(row=1, column=3, padx=5, pady=5, sticky="ew")

        # Fila 2: FROM y TO
        tk.Label(self.frame_config, text="FROM").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_from = tk.Entry(self.frame_config, width=30)
        self.entry_from.insert(0, "fran@hi.com")
        self.entry_from.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(self.frame_config, text="TO").grid(row=2, column=2, sticky="w", pady=5, padx=(10, 0))
        self.entry_to = tk.Entry(self.frame_config, width=20)
        self.entry_to.insert(0, "falvgon416@g.educaand.es")
        self.entry_to.grid(row=2, column=3, padx=5, pady=5, sticky="ew")

        # Fila 3: SUBJECT
        tk.Label(self.frame_config, text="SUBJECT").grid(row=3, column=0, sticky="w", pady=5)
        self.entry_subject = tk.Entry(self.frame_config)
        self.entry_subject.insert(0, "Hi Mailtrap")
        self.entry_subject.grid(row=3, column=1, columnspan=3, sticky="ew", padx=5, pady=5)

        # --- 2. Frame: Notas (Arriba Derecha) ---
        self.frame_notes = tk.LabelFrame(self.root, text="Notas", padx=10, pady=5)
        self.frame_notes.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        notes_text = (
            "• Este GUI envía usando SMTP con STARTTLS (por defecto).\n"
            "• El cuerpo se envía en HTML (Content-Type: text/html).\n"
            "• Recomendado ejecutar desde terminal si la red bloquea puerto\n"
            "• El botón ENVIAR se desactiva durante el envío."
        )
        lbl_notes = tk.Label(self.frame_notes, text=notes_text, justify="left", anchor="nw")
        lbl_notes.pack(fill="both", expand=True)

        # --- 3. Frame: Cuerpo del correo (Abajo Izquierda) ---
        self.frame_body = tk.LabelFrame(self.root, text="Cuerpo del correo (HTML)", padx=5, pady=5)
        self.frame_body.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.text_body = scrolledtext.ScrolledText(self.frame_body, width=40, height=15)
        self.text_body.pack(fill="both", expand=True)
        
        default_html = """<html>
<body>
  <h2>Hola</h2>
  <p>Este es un <b>correo de prueba</b> enviado
desde Tkinter.</p>
  <p>Fecha/hora: <i>(se puede añadir
dinámicamente)</i></p>
</body>
</html>"""
        self.text_body.insert(tk.END, default_html)

        # --- 4. Frame: Salida / Log (Abajo Derecha) ---
        self.frame_log = tk.LabelFrame(self.root, text="Salida / Log", padx=5, pady=5)
        self.frame_log.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)

        self.text_log = scrolledtext.ScrolledText(self.frame_log, width=40, height=15)
        self.text_log.pack(fill="both", expand=True)

        # --- 5. Botones (Abajo Derecha, fuera de los frames) ---
        self.frame_buttons = tk.Frame(self.root)
        self.frame_buttons.grid(row=2, column=0, columnspan=2, sticky="e", padx=10, pady=10)

        self.btn_clear = tk.Button(self.frame_buttons, text="Limpiar log", command=self.clear_log, relief="groove")
        self.btn_clear.pack(side="left", padx=10)

        # Estilo botón ENVIAR: Fondo rojo oscuro, texto blanco
        self.btn_send = tk.Button(
            self.frame_buttons, 
            text="ENVIAR", 
            bg="#a30000", 
            fg="white", 
            font=("Arial", 9, "bold"), 
            padx=20, 
            pady=5,
            command=self.start_send_thread
        )
        self.btn_send.pack(side="left")

    def log(self, message):
        """Agrega un mensaje al área de log."""
        self.text_log.insert(tk.END, message + "\n")
        self.text_log.see(tk.END) # Auto-scroll al final

    def clear_log(self):
        """Limpia el área de log."""
        self.text_log.delete(1.0, tk.END)

    def start_send_thread(self):
        """Inicia el envío en un hilo separado para no congelar la GUI."""
        self.btn_send.config(state="disabled")
        threading.Thread(target=self.send_email, daemon=True).start()

    def send_email(self):
        """Lógica de envío SMTP."""
        host = self.entry_host.get()
        port = self.entry_port.get()
        user = self.entry_user.get()
        password = self.entry_pass.get()
        sender = self.entry_from.get()
        receiver = self.entry_to.get()
        subject = self.entry_subject.get()
        body_content = self.text_body.get("1.0", tk.END)

        self.log("[INFO] Preparando envío...")

        # Crear un contexto SSL seguro por defecto. Esto soluciona errores de "Connection unexpectedly closed".
        context = ssl.create_default_context()

        # Crear el mensaje MIME
        msg = MIMEMultipart()
        msg['From'] = sender
        msg['To'] = receiver
        msg['Subject'] = subject
        msg.attach(MIMEText(body_content, 'html'))

        try:
            self.log(f"[INFO] Conectando a {host}:{port} ...")
            server = smtplib.SMTP(host, int(port))

            self.log("[INFO] EHLO ...")
            code, response = server.ehlo()
            self.log(f"[SERVER] {code} {response.decode('utf-8', errors='ignore')}")

            # WORKAROUND: Forzar PLAIN/LOGIN si CRAM-MD5 está presente para evitar bug de codificación ASCII en algunas versiones de Python.
            if 'cram-md5' in server.esmtp_features.get('auth', '').lower():
                self.log("[WORKAROUND] Se deshabilita CRAM-MD5 para forzar un método de login compatible con UTF-8.")
                server.esmtp_features['auth'] = ' '.join(m for m in server.esmtp_features['auth'].split() if m.upper() != 'CRAM-MD5')

            # Intentar STARTTLS siempre si está disponible (ya que quitamos el checkbox)
            if server.has_extn("STARTTLS"):
                self.log("[INFO] STARTTLS ...")
                code, response = server.starttls(context=context)
                self.log(f"[SERVER] {code} {response.decode('utf-8', errors='ignore')}")
                code, response = server.ehlo() # Es necesario volver a saludar después de STARTTLS
                self.log(f"[SERVER] {code} {response.decode('utf-8', errors='ignore')}")
                # Aplicar el workaround de nuevo tras el segundo EHLO
                if 'cram-md5' in server.esmtp_features.get('auth', '').lower():
                    self.log("[WORKAROUND] Se deshabilita CRAM-MD5 de nuevo tras STARTTLS.")
                    server.esmtp_features['auth'] = ' '.join(m for m in server.esmtp_features['auth'].split() if m.upper() != 'CRAM-MD5')

            # WORKAROUND 2: Parchear auth_plain para usar UTF-8 en lugar de ASCII
            # Esto soluciona el error "ascii codec can't encode character" en contraseñas con tildes/ñ
            def auth_plain_utf8(challenge=None):
                s = "\0%s\0%s" % (server.user, server.password)
                return smtplib.encode_base64(s.encode('utf-8'), eol='')
            server.auth_plain = auth_plain_utf8

            self.log("[INFO] LOGIN ...")
            code, response = server.login(user, password)
            self.log(f"[SERVER] {code} {response.decode('utf-8', errors='ignore')}")
            
            self.log("[INFO] SEND ...")
            errors = server.sendmail(sender, receiver, msg.as_string())
            
            server.quit()
            if errors:
                self.log(f"[SERVER ERROR] {errors}")
            else:
                self.log("[OK] Mensaje enviado y aceptado por el servidor.")
            
        except Exception as e:
            self.log(f"[ERROR] {str(e)}")
        finally:
            self.btn_send.config(state="normal")

if __name__ == "__main__":
    root = tk.Tk()
    app = MailtrapSenderApp(root)
    root.mainloop()
