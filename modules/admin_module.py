import tkinter as tk
from tkinter import ttk, messagebox
import logging
from database.db_connection import db
import config

logger = logging.getLogger(__name__)


class AdminModule:
    def __init__(self, parent):
        self.parent = parent
        self.create_main_frame()

    def create_main_frame(self):
        # Notebook para pestañas de administración
        self.notebook = ttk.Notebook(self.parent)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Pestaña 1: Gestión de Usuarios
        self.users_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.users_tab, text="👥 Usuarios")
        self.create_users_section()

        # Pestaña 2: Configuración del Hotel
        self.config_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.config_tab, text="⚙️ Configuración")
        self.create_config_section()

        # Pestaña 3: Reportes Avanzados
        self.reports_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.reports_tab, text="📈 Reportes")
        self.create_reports_section()

    def create_users_section(self):
        # Frame principal
        main_frame = ttk.Frame(self.users_tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Frame izquierdo: Lista de usuarios
        left_frame = ttk.LabelFrame(main_frame, text="Usuarios del Sistema", padding="10")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        # Treeview para usuarios
        columns = ('id', 'username', 'nombre', 'rol', 'activo')
        self.users_tree = ttk.Treeview(
            left_frame,
            columns=columns,
            show='headings',
            height=15
        )

        self.users_tree.heading('id', text='ID')
        self.users_tree.heading('username', text='Usuario')
        self.users_tree.heading('nombre', text='Nombre')
        self.users_tree.heading('rol', text='Rol')
        self.users_tree.heading('activo', text='Activo')

        self.users_tree.column('id', width=50)
        self.users_tree.column('username', width=100)
        self.users_tree.column('nombre', width=150)
        self.users_tree.column('rol', width=100)
        self.users_tree.column('activo', width=60)

        scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=scrollbar.set)

        self.users_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Botones de acción para usuarios
        user_buttons_frame = ttk.Frame(left_frame)
        user_buttons_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(
            user_buttons_frame,
            text="Actualizar Lista",
            command=self.load_users,
            width=13
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            user_buttons_frame,
            text="➕Nuevo Usuario",
            command=self.create_user_dialog,
            width=15
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            user_buttons_frame,
            text="✏️Editar Usuario",
            command=self.edit_user_dialog,
            width=15
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            user_buttons_frame,
            text="❌Eliminar Usuario",
            command=self.delete_user,
            width=15
        ).pack(side=tk.LEFT, padx=2)

        # Frame derecho: Formulario de usuario
        right_frame = ttk.LabelFrame(main_frame, text="Detalles del Usuario", padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # Campos del formulario
        self.user_fields = {}
        fields = [
            ("Usuario:", "entry", "username"),
            ("Contraseña:", "entry_pass", "password"),
            ("Nombre Completo:", "entry", "nombre"),
            ("Rol:", "combo", "rol"),
            ("Activo:", "check", "activo")
        ]

        for i, (label, field_type, key) in enumerate(fields):
            ttk.Label(right_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)

            if field_type == "entry":
                entry = ttk.Entry(right_frame, width=30)
                entry.grid(row=i, column=1, pady=5, padx=(5, 0))
                self.user_fields[key] = entry
            elif field_type == "entry_pass":
                entry = ttk.Entry(right_frame, width=30, show="*")
                entry.grid(row=i, column=1, pady=5, padx=(5, 0))
                self.user_fields[key] = entry
            elif field_type == "combo":
                combo = ttk.Combobox(
                    right_frame,
                    values=['admin', 'recepcionista'],
                    width=27,
                    state="readonly"
                )
                combo.grid(row=i, column=1, pady=5, padx=(5, 0))
                combo.current(0)
                self.user_fields[key] = combo
            elif field_type == "check":
                var = tk.BooleanVar(value=True)
                check = ttk.Checkbutton(right_frame, variable=var)
                check.grid(row=i, column=1, sticky=tk.W, pady=5, padx=(5, 0))
                self.user_fields[key] = var

        # Botones de acción del formulario
        form_buttons_frame = ttk.Frame(right_frame)
        form_buttons_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)

        ttk.Button(
            form_buttons_frame,
            text="Guardar",
            command=self.save_user,
            width=15
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            form_buttons_frame,
            text="🗑️ Limpiar",
            command=self.clear_user_form,
            width=15
        ).pack(side=tk.RIGHT, padx=5)

        # Cargar usuarios iniciales
        self.load_users()

        # Vincular selección del treeview
        self.users_tree.bind('<<TreeviewSelect>>', self.on_user_select)

    def load_users(self):
        try:
            # Limpiar treeview
            for item in self.users_tree.get_children():
                self.users_tree.delete(item)

            # Consultar usuarios
            query = """
                    SELECT id, username, nombre_completo, rol, activo
                    FROM usuarios
                    ORDER BY id \
                    """

            users = db.execute_query(query)

            # Insertar en treeview
            for user in users:
                self.users_tree.insert('', tk.END, values=(
                    user['id'],
                    user['username'],
                    user['nombre_completo'],
                    user['rol'],
                    'Sí' if user['activo'] else 'No'
                ))

        except Exception as e:
            logger.error(f"Error al cargar usuarios: {e}")
            messagebox.showerror("Error", f"No se pudieron cargar los usuarios: {e}")

    def on_user_select(self, event):
        selection = self.users_tree.selection()
        if not selection:
            return

        item = self.users_tree.item(selection[0])
        user_id = item['values'][0]

        try:
            query = """
                    SELECT username, nombre_completo, rol, activo
                    FROM usuarios
                    WHERE id = %s \
                    """

            result = db.execute_query(query, (user_id,))

            if result:
                user = result[0]
                self.user_fields['username'].delete(0, tk.END)
                self.user_fields['username'].insert(0, user['username'])

                self.user_fields['nombre'].delete(0, tk.END)
                self.user_fields['nombre'].insert(0, user['nombre_completo'])

                # Establecer rol
                role_index = 0
                roles = ['admin', 'recepcionista']
                if user['rol'] in roles:
                    role_index = roles.index(user['rol'])
                self.user_fields['rol'].current(role_index)

                # Establecer estado activo
                self.user_fields['activo'].set(user['activo'])

        except Exception as e:
            logger.error(f"Error al cargar detalles del usuario: {e}")

    def create_user_dialog(self):
        self.clear_user_form()
        messagebox.showinfo("Nuevo Usuario", "Complete el formulario para crear un nuevo usuario")

    def edit_user_dialog(self):
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("Selección requerida", "Por favor seleccione un usuario para editar")
            return

        messagebox.showinfo("Editar Usuario", "Modifique los campos y haga clic en Guardar")

    def save_user(self):
        # Validar campos
        username = self.user_fields['username'].get().strip()
        nombre = self.user_fields['nombre'].get().strip()

        if not username or not nombre:
            messagebox.showwarning("Campos requeridos",
                                   "Usuario y Nombre son campos requeridos")
            return

        try:
            # Verificar si es nuevo usuario o edición
            selection = self.users_tree.selection()

            if selection:
                # Editar usuario existente
                item = self.users_tree.item(selection[0])
                user_id = item['values'][0]

                query = """
                        UPDATE usuarios
                        SET username        = %s, \
                            nombre_completo = %s,
                            rol             = %s, \
                            activo          = %s
                        WHERE id = %s \
                        """

                data = (
                    username,
                    nombre,
                    self.user_fields['rol'].get(),
                    self.user_fields['activo'].get(),
                    user_id
                )

                db.execute_query(query, data)
                messagebox.showinfo("Éxito", "Usuario actualizado exitosamente")

            else:
                # Crear nuevo usuario
                password = self.user_fields['password'].get()
                if not password:
                    messagebox.showwarning("Contraseña requerida",
                                           "La contraseña es requerida para nuevos usuarios")
                    return

                # En producción, aquí se debería hashear la contraseña
                query = """
                        INSERT INTO usuarios
                            (username, password_hash, nombre_completo, rol, activo)
                        VALUES (%s, %s, %s, %s, %s) \
                        """

                data = (
                    username,
                    password,  # En producción, usar bcrypt
                    nombre,
                    self.user_fields['rol'].get(),
                    self.user_fields['activo'].get()
                )

                db.execute_query(query, data)
                messagebox.showinfo("Éxito", "Usuario creado exitosamente")

            # Actualizar lista
            self.load_users()
            self.clear_user_form()

        except Exception as e:
            logger.error(f"Error al guardar usuario: {e}")
            messagebox.showerror("Error", f"No se pudo guardar el usuario: {e}")

    def delete_user(self):
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("Selección requerida",
                                   "Por favor seleccione un usuario para eliminar")
            return

        item = self.users_tree.item(selection[0])
        user_id = item['values'][0]
        username = item['values'][1]

        if messagebox.askyesno("Confirmar Eliminación",
                               f"¿Está seguro de eliminar al usuario '{username}'?"):
            try:
                query = "DELETE FROM usuarios WHERE id = %s"
                db.execute_query(query, (user_id,))

                messagebox.showinfo("Éxito", "Usuario eliminado exitosamente")
                self.load_users()
                self.clear_user_form()

            except Exception as e:
                logger.error(f"Error al eliminar usuario: {e}")
                messagebox.showerror("Error", f"No se pudo eliminar el usuario: {e}")

    def clear_user_form(self):
        for key, widget in self.user_fields.items():
            if isinstance(widget, ttk.Entry):
                widget.delete(0, tk.END)
            elif isinstance(widget, ttk.Combobox):
                widget.set('')
            elif isinstance(widget, tk.BooleanVar):
                widget.set(True)

        # Deseleccionar cualquier usuario en el treeview
        for item in self.users_tree.selection():
            self.users_tree.selection_remove(item)

    def create_config_section(self):
        self.config_vars = {}
        main = ttk.Frame(self.config_tab, padding=20)
        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            main,
            text="Configuración del Sistema Hotelero",
            font=("Arial", 14, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=15)

        fields = [
            ("Nombre del Hotel", "nombre_hotel"),
            ("Dirección", "direccion"),
            ("Teléfono", "telefono"),
            ("RFC", "rfc"),
            ("IVA (%)", "iva"),
        ]

        for i, (label, key) in enumerate(fields, start=1):
            ttk.Label(main, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)

            entry = ttk.Entry(main, width=40)
            entry.grid(row=i, column=1, pady=5)
            self.config_vars[key] = entry

        buttons = ttk.Frame(main)
        buttons.grid(row=len(fields) + 1, column=0, columnspan=2, pady=25)

        ttk.Button(
            buttons,
            text="💾 Guardar Configuración",
            command=self.save_configuration,
            width=22
        ).pack(side=tk.LEFT, padx=10)

        ttk.Button(
            buttons,
            text="🔄 Cargar Configuración",
            command=self.load_configuration,
            width=22
        ).pack(side=tk.LEFT, padx=10)

        self.load_configuration()

    def save_configuration(self):
        try:
            data = {k: v.get().strip() for k, v in self.config_vars.items()}

            exists = db.execute_query(
                "SELECT id FROM configuracion_hotel LIMIT 1"
            )

            if exists:
                db.execute_query("""
                    UPDATE configuracion_hotel
                    SET nombre_hotel=%s, direccion=%s, telefono=%s,
                        rfc=%s, iva=%s, 
                    WHERE id=%s
                """, (
                    data["nombre_hotel"],
                    data["direccion"],
                    data["telefono"],
                    data["rfc"],
                    data["iva"],
                    exists[0]["id"]
                ))
            else:
                db.execute_query("""
                    INSERT INTO configuracion_hotel
                    (nombre_hotel, direccion, telefono, rfc, iva )
                    VALUES (%s,%s,%s,%s,%s,%s)
                """, (
                    data["nombre_hotel"],
                    data["direccion"],
                    data["telefono"],
                    data["rfc"],
                    data["iva"],
                ))

            messagebox.showinfo("Éxito", "Configuración guardada correctamente")

        except Exception as e:
            logger.error(e)
            messagebox.showerror("Error", "No se pudo guardar la configuración")

    def create_reports_section(self):
        # Implementación para reportes avanzados
        pass


    def load_configuration(self):
        try:
            result = db.execute_query(
                "SELECT * FROM configuracion_hotel LIMIT 1"
            )
            if not result:
                return

            cfg = result[0]
            for k, entry in self.config_vars.items():
                entry.delete(0, tk.END)
                entry.insert(0, cfg.get(k, ""))

        except Exception as e:
            logger.error(e)
