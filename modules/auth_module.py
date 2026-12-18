import tkinter as tk
from tkinter import ttk, messagebox
from database.db_connection import db


class LoginWindow:
    def __init__(self, parent, on_login_success):
        self.parent = parent
        self.on_login_success = on_login_success
        self.password_visible = False
        self.create_login_window()

    def create_login_window(self):
        self.window = tk.Toplevel(self.parent)
        self.window.title("Inicio de Sesión")
        self.window.geometry("420x380")
        self.window.resizable(False, False)
        self.window.transient(self.parent)
        self.window.grab_set()

        self.center_window()
        self.configure_styles()
        self.create_widgets()

        self.window.bind("<Return>", lambda e: self.authenticate())

    def center_window(self):
        self.window.update_idletasks()
        w = self.window.winfo_width()
        h = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (w // 2)
        y = (self.window.winfo_screenheight() // 2) - (h // 2)
        self.window.geometry(f"{w}x{h}+{x}+{y}")

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        # Frame
        style.configure(
            "Main.TFrame",
            background="#f3f4f6"
        )

        # Labels
        style.configure(
            "Title.TLabel",
            background="#f3f4f6",
            foreground="#1f2933",
            font=("Arial", 16, "bold")
        )

        style.configure(
            "Subtitle.TLabel",
            background="#f3f4f6",
            foreground="#4b5563",
            font=("Arial", 10)
        )

        # Botones
        style.configure(
            "Primary.TButton",
            background="#2563eb",
            foreground="white",
            font=("Arial", 9, "bold"),
            padding=8
        )

        style.map(
            "Primary.TButton",
            background=[("active", "#1d4ed8")]
        )

        style.configure(
            "Secondary.TButton",
            background="#6b7280",
            foreground="white",
            padding=8
        )

        style.map(
            "Secondary.TButton",
            background=[("active", "#4b5563")]
        )

    def create_widgets(self):
        main_frame = ttk.Frame(self.window, padding=20, style="Main.TFrame")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # LOGO
        try:
            self.logo_img = tk.PhotoImage(file="logo.png")
            ttk.Label(main_frame, image=self.logo_img, background="#f3f4f6").pack(pady=(0, 10))
        except:
            pass

        ttk.Label(main_frame, text="Hotel Santa Fé", style="Title.TLabel").pack(pady=(0, 5))
        ttk.Label(main_frame, text="Sistema de Gestión Hotelera", style="Subtitle.TLabel").pack(pady=(0, 15))
        ttk.Separator(main_frame).pack(fill=tk.X, pady=15)

        input_frame = ttk.Frame(main_frame, style="Main.TFrame")
        input_frame.pack(fill=tk.X, pady=(10, 20))

        ttk.Label(input_frame, text="Usuario: ", background="#f3f4f6", foreground="#1f2933").grid(
            row=0, column=0, sticky=tk.W
        )

        self.username_entry = ttk.Entry(input_frame, width=30)
        self.username_entry.grid(row=1, column=0, pady=5)
        self.add_placeholder(self.username_entry, "Ingrese su usuario")

        ttk.Label(input_frame, text="Contraseña: ", background="#f3f4f6", foreground="#1f2933").grid(
            row=2, column=0, sticky=tk.W, pady=(10, 0)
        )

        password_frame = ttk.Frame(input_frame, style="Main.TFrame")
        password_frame.grid(row=3, column=0, sticky=tk.W, pady=5)

        self.password_entry = ttk.Entry(password_frame, width=26, show="*")
        self.password_entry.pack(side=tk.LEFT)
        self.add_placeholder(self.password_entry, "Ingrese su contraseña")

        self.show_password_btn = ttk.Label(
            password_frame,
            text="👁",
            cursor="hand2",
            foreground="#2563eb",
            background="#f3f4f6"
        )
        self.show_password_btn.pack(side=tk.LEFT, padx=6)
        self.show_password_btn.bind("<Button-1>", lambda e: self.toggle_password())
        ttk.Separator(main_frame).pack(fill=tk.X, pady=10)

        # BOTONES EN LA MISMA LINEA
        button_frame = ttk.Frame(main_frame, style="Main.TFrame")
        button_frame.pack(pady=15)

        ttk.Button(
            button_frame,
            text="Iniciar Sesión",
            command=self.authenticate,
            style="Primary.TButton",
            width=16
        ).grid(row=0, column=0, padx=6)

        ttk.Button(
            button_frame,
            text="Salir",
            command=self.parent.destroy,
            style="Secondary.TButton",
            width=16
        ).grid(row=0, column=1, padx=6)




    def add_placeholder(self, entry, text):
        entry.insert(0, text)
        entry.config(foreground="#9ca3af")

        def on_focus_in(e):
            if entry.get() == text:
                entry.delete(0, tk.END)
                entry.config(foreground="#1f2933")

        def on_focus_out(e):
            if not entry.get():
                entry.insert(0, text)
                entry.config(foreground="#9ca3af")

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

    def toggle_password(self):
        self.password_visible = not self.password_visible
        self.password_entry.config(show="" if self.password_visible else "*")

    def authenticate(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or "Ingrese" in username or not password or "Ingrese" in password:
            messagebox.showwarning("Campos requeridos", "Por favor ingrese usuario y contraseña")
            return

        try:
            query = """
                SELECT id, username, nombre_completo, rol
                FROM usuarios
                WHERE username = %s
                  AND password_hash = %s
                  AND activo = TRUE
            """

            result = db.execute_query(query, (username, password))

            if result:
                user = result[0]
                user_info = {
                    "id": user["id"],
                    "username": user["username"],
                    "nombre": user["nombre_completo"],
                    "rol": user["rol"]
                }

                self.window.destroy()
                self.on_login_success(user_info)
            else:
                messagebox.showerror("Error", "Usuario o contraseña incorrectos")

        except Exception as e:
            messagebox.showerror("Error", f"Error de conexión: {e}")

