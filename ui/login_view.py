import tkinter as tk
from tkinter import ttk, messagebox

class LoginView(ttk.Frame):
    def __init__(self, master, auth_service, on_success):
        super().__init__(master)
        self.auth_service = auth_service
        self.on_success = on_success

        # Layout principal: centra el "card" en la pantalla
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        container = ttk.Frame(self, padding=20)
        container.grid(row=0, column=0, sticky="nsew")
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        card = ttk.Labelframe(container, text="Acceso al sistema", padding=(26, 18))
        card.grid(row=0, column=0, sticky="")  # sin sticky para que quede centrado

        # Ancho "visual" del card (con columnas)
        card.columnconfigure(0, weight=0)
        card.columnconfigure(1, weight=1)

        # Título
        ttk.Label(
            card,
            text="RUTAS - SVP_SUPRALIVE",
            font=("Segoe UI", 14, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 14))

        ttk.Label(
            card,
            text="Inicie sesión con su usuario corporativo",
            foreground="#444"
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 16))

        # Campos
        ttk.Label(card, text="Usuario:").grid(row=2, column=0, sticky="w", pady=8, padx=(0, 12))
        self.entry_login = ttk.Entry(card, width=42)
        self.entry_login.grid(row=2, column=1, sticky="ew", pady=8)

        ttk.Label(card, text="Clave:").grid(row=3, column=0, sticky="w", pady=8, padx=(0, 12))
        self.entry_pass = ttk.Entry(card, width=42, show="*")
        self.entry_pass.grid(row=3, column=1, sticky="ew", pady=8)

        # Botones
        btns = ttk.Frame(card)
        btns.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(16, 0))
        btns.columnconfigure(0, weight=1)

        self.btn_login = ttk.Button(btns, text="Ingresar", command=self._login)
        self.btn_login.grid(row=0, column=0, sticky="ew")

        # Tip
        ttk.Label(
            card,
            text="Tip: Presione Enter para ingresar",
            foreground="#666"
        ).grid(row=5, column=0, columnspan=2, sticky="w", pady=(12, 0))

        # Bind Enter
        self.entry_login.bind("<Return>", lambda e: self._login())
        self.entry_pass.bind("<Return>", lambda e: self._login())

        self.entry_login.focus_set()

    def _login(self):
        login_raw = self.entry_login.get()
        pass_raw  = self.entry_pass.get()

        # Debug: longitudes (sin mostrar el password)
        pass_bytes = pass_raw.encode("utf-8", errors="replace")
        print("DEBUG UI => login_len:", len(login_raw),
              "| pass_len_chars:", len(pass_raw),
              "| pass_len_bytes:", len(pass_bytes))

        # Limpieza fuerte (quita espacios, saltos, tabs y caracteres invisibles comunes)
        def limpiar(s: str) -> str:
            if s is None:
                return ""
            s = s.strip()
            invisibles = ["\u200b", "\u200c", "\u200d", "\ufeff"]  # zero-width, BOM
            for ch in invisibles:
                s = s.replace(ch, "")
            s = s.replace("\r", "").replace("\n", "").replace("\t", "")
            return s

        login = limpiar(login_raw)
        password = limpiar(pass_raw)

        # Debug: después de limpiar
        pass_bytes2 = password.encode("utf-8", errors="replace")
        print("DEBUG UI CLEAN => pass_len_chars:", len(password), "| pass_len_bytes:", len(pass_bytes2))

        if not login or not password:
            messagebox.showwarning("Validación", "Ingrese usuario/correo y clave.")
            return

        if len(pass_bytes2) > 72:
            messagebox.showerror(
                "Clave inválida",
                f"La clave ingresada tiene {len(pass_bytes2)} bytes y bcrypt solo admite hasta 72.\n"
                f"Revise que no esté pegando espacios o caracteres invisibles."
            )
            return

        try:
            usuario = self.auth_service.autenticar(login, password)
            if not usuario:
                messagebox.showerror("Acceso denegado", "Credenciales inválidas.")
                return

            self.on_success(usuario)

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar sesión.\n\nDetalle:\n{e}")