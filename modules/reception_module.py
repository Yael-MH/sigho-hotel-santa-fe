import tkinter as tk
import uuid
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import logging
from database.db_connection import db
import config

logger = logging.getLogger(__name__)


class ReceptionModule:
    def __init__(self, parent):
        self.parent = parent
        self.current_date = datetime.now().strftime('%d/%m/%Y')

        self.create_main_frame()
        self.load_dashboard_data()
        self.load_bookings()
        self.load_guests()

    def create_main_frame(self):
        """Crear el frame principal con todas las pestañas"""
        self.notebook = ttk.Notebook(self.parent)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Crear todas las pestañas
        self.create_dashboard_tab()
        self.create_checkin_tab()
        self.create_booking_tab()
        self.create_guests_tab()
        self.create_rooms_tab()

    # PESTAÑA 1: MENU PRINCIPAL
    def create_dashboard_tab(self):
        """Crear pestaña del Dashboard"""
        self.dashboard_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_tab, text=" MENU ")

        # Frame principal del Menu
        main_frame = ttk.Frame(self.dashboard_tab, padding="12")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Frame superior: Bienvenida y fecha
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=(0, 20))

        ttk.Label(
            top_frame,
            text=f"Hotel Santa Fé - Sistema de Gestión",
            font=("Arial", 22, "bold"),
            foreground="#2c3e50"
        ).pack(side=tk.LEFT)

        ttk.Label(
            top_frame,
            text=f"Fecha: {self.current_date}",
            font=("Arial", 11),
            foreground="#1B3A4B"
        ).pack(side=tk.RIGHT)

        # Frame de métricas en tiempo real
        metrics_frame = ttk.LabelFrame(main_frame, text="📈 Métricas en Tiempo Real", padding="15")
        metrics_frame.pack(fill=tk.X, pady=(0, 15))

        # Crear 4 métricas
        self.metrics = {}
        metrics_data = [
            ("Ocupación Actual", "ocupacion", "0%", "#3498db"),
            ("Habitaciones Libres", "libres", "0", "#2ecc71"),
            ("Entradas de Hoy", "checkins", "0", "#9b59b6"),
            ("Pagos Pendientes", "checkouts", "0", "#e74c3c")
        ]

        for i, (title, key, default_value, color) in enumerate(metrics_data):
            metric_frame = ttk.Frame(metrics_frame)
            metric_frame.grid(row=0, column=i, padx=10, pady=5, sticky=(tk.W, tk.E))

            ttk.Label(
                metric_frame,
                text=title,
                font=("Arial", 10)
            ).pack()

            self.metrics[key] = ttk.Label(
                metric_frame,
                text=default_value,
                font=("Arial", 20, "bold"),
                foreground=color
            )
            self.metrics[key].pack()

        # Frame de alertas
        alerts_frame = ttk.LabelFrame(main_frame, text="🚨 Alertas del Sistema", padding="10")
        alerts_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Lista de alertas
        self.alerts_tree = ttk.Treeview(
            alerts_frame,
            columns=('tipo', 'mensaje', 'fecha'),
            show='headings',
            height=8
        )

        self.alerts_tree.heading('tipo', text='Tipo')
        self.alerts_tree.heading('mensaje', text='Mensaje')
        self.alerts_tree.heading('fecha', text='Fecha')

        self.alerts_tree.column('tipo', width=100)
        self.alerts_tree.column('mensaje', width=300)
        self.alerts_tree.column('fecha', width=150)

        scrollbar = ttk.Scrollbar(alerts_frame, orient=tk.VERTICAL, command=self.alerts_tree.yview)
        self.alerts_tree.configure(yscrollcommand=scrollbar.set)

        self.alerts_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Frame de acciones rápidas
        actions_frame = ttk.LabelFrame(main_frame, text="⚡ Acciones Rápidas", padding="10")
        actions_frame.pack(fill=tk.X)

        actions = [
            ("🏨 Nuevo Registro", self.show_checkin_tab, "#27ae60"),
            ("📅 Nueva Reserva", self.show_booking_tab, "#3498db"),
            ("🛏️ Ver Habitaciones", self.show_rooms_tab, "#9b59b6"),
            ("📊 Generar Reporte", self.generate_report, "#2A2A2A")
        ]

        for text, command, color in actions:
            btn = tk.Button(
                actions_frame,
                text=text,
                command=command,
                bg=color,
                fg='white',
                font=("Arial", 10, "bold"),
                padx=15,
                pady=8,
                cursor="hand2",
                relief=tk.RAISED,
                borderwidth=2
            )
            btn.pack(side=tk.LEFT, padx=10, pady=5)

    # PESTAÑA 2: CHECK-IN
    def create_checkin_tab(self):
        """Crear pestaña de Check-in"""
        self.checkin_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.checkin_tab, text="🏨 Registro Entrada")

        # Frame principal con paneles divididos
        paned_window = ttk.PanedWindow(self.checkin_tab, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Panel izquierdo: Datos del huésped
        left_panel = ttk.LabelFrame(paned_window, text="📝 Datos del Huésped", padding="20")
        paned_window.add(left_panel, weight=1)

        self.create_checkin_form(left_panel)

        # Panel derecho: Selección de habitación
        right_panel = ttk.LabelFrame(paned_window, text="🛏️ Selección de Habitación", padding="20")
        paned_window.add(right_panel, weight=1)

        self.create_room_selection(right_panel)

    def create_checkin_form(self, parent):
        """Crear formulario de check-in"""
        self.checkin_fields = {}
        row = 0

        # Nombre completo
        ttk.Label(parent, text="Nombre Completo: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.checkin_fields['nombre'] = ttk.Entry(parent, width=30)
        self.checkin_fields['nombre'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Tipo de identificación
        ttk.Label(parent, text="Tipo Identificación: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.checkin_fields['tipo_ident'] = ttk.Combobox(
            parent,
            values=["INE", "Pasaporte", "Licencia Conducir", "Otro"],
            width=27,
            state="readonly"
        )
        self.checkin_fields['tipo_ident'].grid(row=row, column=1, padx=(10, 0), pady=5)
        self.checkin_fields['tipo_ident'].current(0)
        row += 1

        # Número de identificación
        ttk.Label(parent, text="Número Identificación: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.checkin_fields['num_ident'] = ttk.Entry(parent, width=30)
        self.checkin_fields['num_ident'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Email
        ttk.Label(parent, text="Email:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.checkin_fields['email'] = ttk.Entry(parent, width=30)
        self.checkin_fields['email'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Teléfono
        ttk.Label(parent, text="Teléfono: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.checkin_fields['telefono'] = ttk.Entry(parent, width=30)
        self.checkin_fields['telefono'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Tipo de cliente
        ttk.Label(parent, text="Tipo Cliente:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.checkin_fields['tipo_cliente'] = ttk.Combobox(
            parent,
            values=["Individual", "Corporativo", "Agencia"],
            width=27,
            state="readonly"
        )
        self.checkin_fields['tipo_cliente'].grid(row=row, column=1, padx=(10, 0), pady=5)
        self.checkin_fields['tipo_cliente'].current(0)
        row += 1

        # Fecha de entrada
        ttk.Label(parent, text="Fecha Entrada: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.checkin_fields['fecha_entrada'] = ttk.Entry(parent, width=30)
        self.checkin_fields['fecha_entrada'].grid(row=row, column=1, padx=(10, 0), pady=5)
        self.checkin_fields['fecha_entrada'].insert(0, datetime.now().strftime('%Y-%m-%d'))
        row += 1

        # Fecha de salida
        ttk.Label(parent, text="Fecha Salida: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.checkin_fields['fecha_salida'] = ttk.Entry(parent, width=30)
        self.checkin_fields['fecha_salida'].grid(row=row, column=1, padx=(10, 0), pady=5)
        tomorrow = datetime.now() + timedelta(days=1)
        self.checkin_fields['fecha_salida'].insert(0, tomorrow.strftime('%Y-%m-%d'))
        row += 1

        # Botón para calcular noches automáticamente
        calcular_frame = ttk.Frame(parent)
        calcular_frame.grid(row=row, column=0, columnspan=2, pady=5)

        ttk.Button(
            calcular_frame,
            text="Calcular Días",
            command=self.calcular_noches_checkin,
            width=22
        ).pack(side=tk.LEFT, padx=5)

        self.checkin_fields['noches_label'] = ttk.Label(calcular_frame, text="Días: 1")
        self.checkin_fields['noches_label'].pack(side=tk.LEFT, padx=5)
        row += 1

        # Adultos
        ttk.Label(parent, text="Adultos: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        adultos_frame = ttk.Frame(parent)
        adultos_frame.grid(row=row, column=1, padx=(10, 0), pady=5, sticky=tk.W)

        self.checkin_fields['adultos'] = tk.Spinbox(adultos_frame, from_=1, to=10, width=5)
        self.checkin_fields['adultos'].pack(side=tk.LEFT)
        self.checkin_fields['adultos'].delete(0, tk.END)
        self.checkin_fields['adultos'].insert(0, "1")
        row += 1

        # Niños
        ttk.Label(parent, text="Niños:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ninos_frame = ttk.Frame(parent)
        ninos_frame.grid(row=row, column=1, padx=(10, 0), pady=5, sticky=tk.W)

        self.checkin_fields['ninos'] = tk.Spinbox(ninos_frame, from_=0, to=10, width=5)
        self.checkin_fields['ninos'].pack(side=tk.LEFT)
        self.checkin_fields['ninos'].delete(0, tk.END)
        self.checkin_fields['ninos'].insert(0, "0")
        row += 1

        # Observaciones
        ttk.Label(parent, text="Observaciones:").grid(row=row, column=0, sticky=tk.NW, pady=5)
        self.checkin_fields['observaciones'] = tk.Text(parent, width=30, height=4)
        self.checkin_fields['observaciones'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Botones de acción
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)

        tk.Button(
            button_frame,
            text="Registrar y Pagar",
            command=self.register_checkin_and_open_payment,
            width=20,
            bg="#2E8B57",  # Color de fondo
            fg="white",  # Color del texto
            font=("Arial", 12),
            relief="raised",
            bd=2
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            button_frame,
            text="🗑️Limpiar Formulario",
            command=self.clear_checkin_form,
            width=22,
            bg="#8A2BE2",  # Color de fondo morado (BlueViolet)
            fg="white",  # Color del texto blanco
            font=("Arial", 12),
            relief="raised",
            bd=2
        ).pack(side=tk.LEFT, padx=10)

    def create_room_selection(self, parent):
        """Crear sección de selección de habitación"""
        # Frame de filtros
        filter_frame = ttk.Frame(parent)
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        # Filtro por piso
        ttk.Label(filter_frame, text="Piso:").pack(side=tk.LEFT, padx=(0, 5))
        self.room_floor_filter = ttk.Combobox(
            filter_frame,
            values=["Todos", "2", "3"],
            width=10,
            state="readonly"
        )
        self.room_floor_filter.pack(side=tk.LEFT, padx=(0, 15))
        self.room_floor_filter.current(0)

        # Filtro por tipo
        ttk.Label(filter_frame, text="Tipo:").pack(side=tk.LEFT, padx=(0, 5))
        self.room_type_filter = ttk.Combobox(
            filter_frame,
            values=["Todos", "Matrimonial", "King Size", "Doble", "Triple"],
            width=12,
            state="readonly"
        )
        self.room_type_filter.pack(side=tk.LEFT, padx=(0, 15))
        self.room_type_filter.current(0)

        # Filtro por categoría
        ttk.Label(filter_frame, text="Categoría:").pack(side=tk.LEFT, padx=(0, 5))
        self.room_category_filter = ttk.Combobox(
            filter_frame,
            values=["Todos", "Estándar", "Lujo"],
            width=12,
            state="readonly"
        )
        self.room_category_filter.pack(side=tk.LEFT, padx=(0, 15))
        self.room_category_filter.current(0)

        # Botón de búsqueda
        ttk.Button(
            filter_frame,
            text="🔍 Buscar Habitaciones",
            command=self.search_available_rooms
        ).pack(side=tk.RIGHT)

        # Treeview para mostrar habitaciones disponibles
        columns = ('numero', 'piso', 'tipo', 'categoria', 'tarifa', 'capacidad')
        self.rooms_tree = ttk.Treeview(
            parent,
            columns=columns,
            show='headings',
            height=12
        )

        # Configurar columnas
        for col in columns:
            self.rooms_tree.heading(col, text=col.capitalize())
            width = 80 if col != 'categoria' else 90
            self.rooms_tree.column(col, width=width)

        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.rooms_tree.yview)
        self.rooms_tree.configure(yscrollcommand=scrollbar.set)

        self.rooms_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Información de la habitación seleccionada
        info_frame = ttk.LabelFrame(parent, text="Información de Habitación:", padding="10")
        info_frame.pack(fill=tk.X, pady=(10, 0))

        self.room_info_label = ttk.Label(
            info_frame,
            text="Seleccione una habitación para ver detalles",
            font=("Arial", 10)
        )
        self.room_info_label.pack()

        # Vincular evento de selección
        self.rooms_tree.bind('<<TreeviewSelect>>', self.on_room_select)

        # Cargar habitaciones iniciales
        self.search_available_rooms()

    def register_checkin_and_open_payment(self):
        """Registrar check-in y abrir ventana de pago"""
        try:
            # Validar campos requeridos
            required_fields = ['nombre', 'tipo_ident', 'num_ident', 'telefono',
                               'fecha_entrada', 'fecha_salida']
            for field in required_fields:
                if not self.checkin_fields[field].get().strip():
                    messagebox.showwarning("Campos requeridos",
                                           f"El campo '{field}' es obligatorio")
                    return

            # Validar fechas
            fecha_entrada = self.checkin_fields['fecha_entrada'].get()
            fecha_salida = self.checkin_fields['fecha_salida'].get()

            fecha_entrada_dt = datetime.strptime(fecha_entrada, '%Y-%m-%d')
            fecha_salida_dt = datetime.strptime(fecha_salida, '%Y-%m-%d')

            if fecha_salida_dt <= fecha_entrada_dt:
                messagebox.showwarning("Fechas inválidas",
                                       "La fecha de salida debe ser posterior a la de entrada")
                return

            # Calcular noches
            noches = (fecha_salida_dt - fecha_entrada_dt).days

            # Validar habitación seleccionada
            selection = self.rooms_tree.selection()
            if not selection:
                messagebox.showwarning("Habitación requerida",
                                       "Seleccione una habitación disponible")
                return

            room_item = self.rooms_tree.item(selection[0])
            room_number = room_item['values'][0]
            tarifa_noche = float(room_item['values'][4].replace('$', '').replace(',', ''))


            #Calcular total
            subtotal_habitacion = tarifa_noche * noches
            iva_habitacion = subtotal_habitacion * 0.16
            total_habitacion = subtotal_habitacion + iva_habitacion

            # Guardar datos temporalmente para el pago
            self.temp_checkin_data = {
                'nombre': self.checkin_fields['nombre'].get(),
                'tipo_ident': self.checkin_fields['tipo_ident'].get(),
                'num_ident': self.checkin_fields['num_ident'].get(),
                'email': self.checkin_fields['email'].get(),
                'telefono': self.checkin_fields['telefono'].get(),
                'tipo_cliente': self.checkin_fields['tipo_cliente'].get(),
                'fecha_entrada': fecha_entrada,
                'fecha_salida': fecha_salida,
                'adultos': int(self.checkin_fields['adultos'].get()),
                'ninos': int(self.checkin_fields['ninos'].get()),
                'observaciones': self.checkin_fields['observaciones'].get('1.0', tk.END).strip(),
                'room_number': room_number,
                'tarifa_noche': tarifa_noche,
                'noches': noches,
                'subtotal': subtotal_habitacion,
                'iva': iva_habitacion,
                'total': total_habitacion
            }

            # Abrir ventana de pago
            self.open_payment_window()

        except ValueError as e:
            logger.error(f"Error de formato de fecha: {e}")
            messagebox.showerror("Error de fecha",
                                 "Formato de fecha inválido. Use AAAA-MM-DD")
        except Exception as e:
            logger.error(f"Error al registrar entrada: {e}")
            messagebox.showerror("Error", f"No se pudo registrar el check-in:\n{e}")

    def open_payment_window(self):
        """Abrir ventana de pago después del registro"""
        if not hasattr(self, 'temp_checkin_data'):
            return

        payment_window = tk.Toplevel(self.parent)
        payment_window.title(" Proceso de Pago")
        payment_window.geometry("700x650")
        payment_window.resizable(False, False)

        # Centrar ventana
        payment_window.update_idletasks()
        width = payment_window.winfo_width()
        height = payment_window.winfo_height()
        x = (payment_window.winfo_screenwidth() // 2) - (width // 2)
        y = (payment_window.winfo_screenheight() // 2) - (height // 2)
        payment_window.geometry(f'{width}x{height}+{x}+{y}')

        # Frame principal
        main_frame = ttk.Frame(payment_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        ttk.Label(
            main_frame,
            text=" PROCESO DE PAGO ",
            font=("Arial", 16, "bold")
        ).pack(pady=(0, 20))

        # Información de la reserva
        info_text = f"""
            RESUMEN DE RESERVA
        {'=' * 40}
        👤 Huésped: {self.temp_checkin_data['nombre']}
        🏨 Habitación: {self.temp_checkin_data['room_number']}
        📅 Entrada: {self.temp_checkin_data['fecha_entrada']}
        📅 Salida: {self.temp_checkin_data['fecha_salida']}
        ⏱️ Noches: {self.temp_checkin_data['noches']}
        💰 Tarifa por día/noche: ${self.temp_checkin_data['tarifa_noche']:.2f}
        """

        ttk.Label(main_frame, text=info_text, font=("Arial", 11)).pack(pady=(0, 20))

        # Frame de detalles de pago
        payment_frame = ttk.LabelFrame(main_frame, text="Detalles del Pago: ", padding="15")
        payment_frame.pack(fill=tk.X, pady=(0, 10))

        row = 0

        # Subtotal
        ttk.Label(payment_frame, text="Subtotal: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        subtotal_label = ttk.Label(payment_frame, text=f"${self.temp_checkin_data['subtotal']:.2f}",
                                   font=("Arial", 10, "bold"))
        subtotal_label.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        row += 1

        # Consumos adicionales
        ttk.Label(payment_frame, text="Consumos adicionales:").grid(row=row, column=0, sticky=tk.W, pady=5)
        extras_entry = ttk.Entry(payment_frame, width=15)
        extras_entry.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        extras_entry.insert(0, "0")
        row += 1

        # IVA (solo de la habitación)
        ttk.Label(payment_frame, text="IVA (16%): ").grid(row=row, column=0, sticky=tk.W, pady=5)
        iva_label = ttk.Label(payment_frame, text=f"${self.temp_checkin_data['iva']:.2f}",
                              font=("Arial", 10, "bold"))
        iva_label.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        row += 1

        # Total
        ttk.Label(payment_frame, text="TOTAL:", font=("Arial", 11, "bold")).grid(row=row, column=0, sticky=tk.W,
                                                                                 pady=15)
        total_label = ttk.Label(payment_frame, text=f"${self.temp_checkin_data['total']:.2f}",
                                font=("Arial", 14, "bold"), foreground="#e74c3c")
        total_label.grid(row=row, column=1, sticky=tk.W, pady=15, padx=(10, 0))
        row += 1

        # Método de pago
        ttk.Label(payment_frame, text="Método de Pago:").grid(row=row, column=0, sticky=tk.W, pady=5)
        payment_method = ttk.Combobox(
            payment_frame,
            values=["Efectivo", "Tarjeta Crédito", "Tarjeta Débito", "Transferencia"],
            width=18,
            state="readonly"
        )
        payment_method.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        payment_method.current(0)
        row += 1

        # Referencia de pago (se guardará en observaciones)
        ttk.Label(payment_frame, text="Ref./Observaciones:").grid(row=row, column=0, sticky=tk.W, pady=5)
        payment_reference = ttk.Entry(payment_frame, width=20)
        payment_reference.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # Función para actualizar total cuando cambian los extras - CORREGIDA
        def update_total():
            try:
                extras = float(extras_entry.get() if extras_entry.get() else 0)
                # Los extras NO tienen IVA
                subtotal_habitacion = self.temp_checkin_data['subtotal']
                iva_habitacion = self.temp_checkin_data['iva']
                total_habitacion_con_iva = self.temp_checkin_data['total']
                nuevo_total = total_habitacion_con_iva + extras  # Extras se suman directo (sin IVA)

                # Actualizar labels (el subtotal e IVA NO cambian)
                total_label.config(text=f"${nuevo_total:.2f}")
            except ValueError:
                pass  # Si el usuario escribe algo no numérico

        extras_entry.bind("<KeyRelease>", lambda e: update_total())

        # Botones de acción
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=20)

        def procesar_pago():
            try:
                # Registrar huésped en la base de datos
                guest_query = """
                              INSERT INTO huespedes
                              (nombre_completo, tipo_identificacion, numero_identificacion,
                               email, telefono, tipo_cliente)
                              VALUES (%s, %s, %s, %s, %s, %s) \
                              """

                guest_data = (
                    self.temp_checkin_data['nombre'],
                    self.temp_checkin_data['tipo_ident'],
                    self.temp_checkin_data['num_ident'],
                    self.temp_checkin_data['email'],
                    self.temp_checkin_data['telefono'],
                    self.temp_checkin_data['tipo_cliente']
                )

                guest_id = db.execute_query(guest_query, guest_data)

                # Obtener ID de la habitación
                room_query = "SELECT id FROM habitaciones WHERE numero = %s"
                room_result = db.execute_query(room_query, (self.temp_checkin_data['room_number'],))

                if not room_result:
                    raise Exception("Habitación no encontrada")

                room_id = room_result[0]['id']

                # Calcular total con extras
                extras = float(extras_entry.get() if extras_entry.get() else 0)

                # Obtener datos de la habitación
                subtotal_habitacion = self.temp_checkin_data['subtotal']
                iva_habitacion = self.temp_checkin_data['iva']
                total_habitacion_con_iva = self.temp_checkin_data['total']

                # Calcular nuevo total
                nuevo_total = total_habitacion_con_iva + extras

                # Crear reserva con estado Check-in - CORREGIDO (agregar subtotal e iva)
                booking_query = """
                                INSERT INTO reservas
                                (id_huesped, id_habitacion, fecha_entrada, fecha_salida,
                                 estado, total, subtotal, iva, adultos, ninos, requerimientos_especiales)
                                VALUES (%s, %s, %s, %s, 'Check-in', %s, %s, %s, %s, %s, %s) \
                                """

                booking_data = (
                    guest_id,
                    room_id,
                    self.temp_checkin_data['fecha_entrada'],
                    self.temp_checkin_data['fecha_salida'],
                    nuevo_total,
                    subtotal_habitacion,
                    iva_habitacion,
                    self.temp_checkin_data['adultos'],
                    self.temp_checkin_data['ninos'],
                    self.temp_checkin_data['observaciones']
                )

                booking_id = db.execute_query(booking_query, booking_data)

                # Actualizar estado de la habitación a OCUPADA
                update_room_query = "UPDATE habitaciones SET estado = 'Ocupada' WHERE id = %s"
                db.execute_query(update_room_query, (room_id,))

                # Generar folio único para la factura
                import uuid
                folio_factura = f"FAC-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"

                # Crear factura con estado Pagada - CORREGIDO según tu estructura
                invoice_query = """
                                INSERT INTO facturas
                                (id_reserva, folio, total, subtotal, iva, estatus, metodo_pago, observaciones)
                                VALUES (%s, %s, %s, %s, %s, 'Pagada', %s, %s) \
                                """

                db.execute_query(invoice_query, (
                    booking_id,
                    folio_factura,  # Folio único
                    nuevo_total,  # Total final
                    subtotal_habitacion,  # Subtotal de habitación
                    iva_habitacion,  # IVA de habitación
                    payment_method.get(),
                    f"Check-in registrado. Ref: {payment_reference.get()}" if payment_reference.get() else "Check-in sin referencia"
                ))

                # Mostrar confirmación
                messagebox.showinfo("✅ Pago Completado",
                                    f"Check-in y pago procesados exitosamente\n\n"
                                    f"📋 ID Reserva: {booking_id}\n"
                                    f"📄 Folio Factura: {folio_factura}\n"
                                    f"👤 Huésped ID: {guest_id}\n"
                                    f"🏨 Habitación: {self.temp_checkin_data['room_number']}\n"
                                    f"💰 Total pagado: ${nuevo_total:.2f}\n"
                                    f"💳 Método: {payment_method.get()}")

                # Cerrar ventana
                payment_window.destroy()

                # Limpiar formulario y actualizar datos
                self.clear_checkin_form()
                self.search_available_rooms()
                self.load_dashboard_data()
                self.load_bookings()
                self.load_guests()

            except Exception as e:
                logger.error(f"Error al realizar pago: {e}")
                messagebox.showerror("Error", f"No se pudo procesar el pago:\n{e}")

        def cancelar():
            payment_window.destroy()

        ttk.Button(
            button_frame,
            text="Confirmar Pago",
            command=procesar_pago,
            width=22
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame,
            text="Cancelar",
            command=cancelar,
            width=22
        ).pack(side=tk.RIGHT, padx=5)

    def calcular_noches_checkin(self):
        """Calcular automáticamente el número de noches"""
        try:
            fecha_entrada = self.checkin_fields['fecha_entrada'].get()
            fecha_salida = self.checkin_fields['fecha_salida'].get()

            fecha_entrada_dt = datetime.strptime(fecha_entrada, '%Y-%m-%d')
            fecha_salida_dt = datetime.strptime(fecha_salida, '%Y-%m-%d')

            if fecha_salida_dt <= fecha_entrada_dt:
                messagebox.showwarning("Fechas inválidas",
                                       "La fecha de salida debe ser posterior a la de entrada")
                return

            noches = (fecha_salida_dt - fecha_entrada_dt).days
            self.checkin_fields['noches_label'].config(text=f"Noches: {noches}")

        except ValueError:
            messagebox.showerror("Error de formato",
                                 "Formato de fecha inválido. Use AAAA-MM-DD")

    def clear_checkin_form(self):
        """Limpiar formulario de check-in"""
        for key, widget in self.checkin_fields.items():
            if isinstance(widget, ttk.Entry):
                if key == 'fecha_entrada':
                    widget.delete(0, tk.END)
                    widget.insert(0, datetime.now().strftime('%Y-%m-%d'))
                elif key == 'fecha_salida':
                    widget.delete(0, tk.END)
                    tomorrow = datetime.now() + timedelta(days=1)
                    widget.insert(0, tomorrow.strftime('%Y-%m-%d'))
                elif key not in ['noches_label']:
                    widget.delete(0, tk.END)
            elif isinstance(widget, ttk.Combobox):
                if key == 'tipo_ident':
                    widget.current(0)
                elif key == 'tipo_cliente':
                    widget.current(0)
            elif isinstance(widget, tk.Spinbox):
                if key == 'adultos':
                    widget.delete(0, tk.END)
                    widget.insert(0, "1")
                elif key == 'ninos':
                    widget.delete(0, tk.END)
                    widget.insert(0, "0")
            elif isinstance(widget, tk.Text):
                widget.delete('1.0', tk.END)
            elif isinstance(widget, ttk.Label) and key == 'noches_label':
                widget.config(text="Noches: 1")

    # PESTAÑA 3: RESERVAS
    def create_booking_tab(self):
        """Crear pestaña de Reservas"""
        self.booking_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.booking_tab, text="📅 Reservas")

        # Frame principal
        main_frame = ttk.Frame(self.booking_tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Frame de controles superiores
        control_frame = ttk.LabelFrame(main_frame, text="🔍 Filtros de Búsqueda", padding="10")
        control_frame.pack(fill=tk.X, pady=(0, 10))

        # Filtros en una fila
        filters_frame = ttk.Frame(control_frame)
        filters_frame.pack(fill=tk.X)

        # Filtro por estado
        ttk.Label(filters_frame, text="Estado:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.booking_status_filter = ttk.Combobox(
            filters_frame,
            values=["Todos", "Pendiente", "Check-out", "Check-in", "Confirmada", "Cancelada"],
            width=15,
            state="readonly"
        )
        self.booking_status_filter.grid(row=0, column=1, padx=(0, 15))
        self.booking_status_filter.current(0)

        # Filtro por fecha desde
        ttk.Label(filters_frame, text="Desde:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.booking_date_from = ttk.Entry(filters_frame, width=12)
        self.booking_date_from.grid(row=0, column=3, padx=(0, 15))
        self.booking_date_from.insert(0, datetime.now().strftime('%Y-%m-%d'))

        # Filtro por fecha hasta
        ttk.Label(filters_frame, text="Hasta:").grid(row=0, column=4, sticky=tk.W, padx=(0, 5))
        self.booking_date_to = ttk.Entry(filters_frame, width=12)
        self.booking_date_to.grid(row=0, column=5, padx=(0, 15))
        next_month = datetime.now() + timedelta(days=30)
        self.booking_date_to.insert(0, next_month.strftime('%Y-%m-%d'))

        # Botones de filtro
        button_frame = ttk.Frame(filters_frame)
        button_frame.grid(row=0, column=6, padx=(15, 0))

        ttk.Button(
            button_frame,
            text="🔍 Buscar",
            command=self.load_bookings,
            width=10
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            button_frame,
            text=" Actualizar",
            command=self.load_bookings,
            width=15
        ).pack(side=tk.LEFT, padx=2)

        # Treeview para reservas
        columns = ('id', 'huesped', 'habitacion', 'entrada', 'salida', 'estado', 'total', 'fecha_reserva')
        self.bookings_tree = ttk.Treeview(
            main_frame,
            columns=columns,
            show='headings',
            height=15
        )

        # Configurar columnas
        column_widths = {
            'id': 50,
            'huesped': 150,
            'habitacion': 80,
            'entrada': 100,
            'salida': 100,
            'estado': 100,
            'total': 80,
            'fecha_reserva': 120
        }

        for col in columns:
            self.bookings_tree.heading(col, text=col.capitalize())
            self.bookings_tree.column(col, width=column_widths.get(col, 100))

        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.bookings_tree.yview)
        self.bookings_tree.configure(yscrollcommand=scrollbar.set)

        self.bookings_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Frame de botones de acción
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=(10, 0))

        # Botones a la izquierda
        left_buttons = ttk.Frame(action_frame)
        left_buttons.pack(side=tk.LEFT)

        ttk.Button(
            left_buttons,
            text="📋 Ver Detalles",
            command=self.show_booking_details,
            width=15
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            left_buttons,
            text="✏️Modificar",
            command=self.modify_booking,
            width=15
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            left_buttons,
            text="❌Cancelar",
            command=self.cancel_booking,
            width=15
        ).pack(side=tk.LEFT, padx=2)

        # Botones a la derecha
        right_buttons = ttk.Frame(action_frame)
        right_buttons.pack(side=tk.RIGHT)

        ttk.Button(
            right_buttons,
            text="➕ Nueva Reserva",
            command=self.new_booking,
            width=15
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            right_buttons,
            text="📤 Exportar",
            command=self.export_bookings,
            width=15
        ).pack(side=tk.LEFT, padx=2)

    # PESTAÑA 4: HUÉSPEDES
    def create_guests_tab(self):
        """Crear pestaña de Huéspedes"""
        self.guests_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.guests_tab, text="👥Huéspedes")

        # Frame principal con paneles divididos
        paned_window = ttk.PanedWindow(self.guests_tab, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True, padx=11, pady=11)

        # Panel izquierdo: Lista de huéspedes
        left_panel = ttk.LabelFrame(paned_window, text="📋 Lista de Huéspedes", padding="10")
        paned_window.add(left_panel, weight=1)

        self.create_guests_list(left_panel)

        # Panel derecho: Detalles del huésped
        right_panel = ttk.LabelFrame(paned_window, text="📄 Detalles del Huésped", padding="10")
        paned_window.add(right_panel, weight=1)

        self.create_guest_details(right_panel)

    def create_guests_list(self, parent):
        """Crear lista de huéspedes"""
        # Frame de búsqueda
        search_frame = ttk.Frame(parent)
        search_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(search_frame, text="Buscar:").pack(side=tk.LEFT, padx=(0, 5))
        self.guest_search_entry = ttk.Entry(search_frame, width=30)
        self.guest_search_entry.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            search_frame,
            text="🔍",
            command=self.search_guests,
            width=5
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            search_frame,
            text="🔄",
            command=self.load_guests,
            width=5
        ).pack(side=tk.LEFT)

        # Treeview para huéspedes
        columns = ('id', 'nombre', 'tipo_id', 'num_id', 'telefono', 'tipo_cliente', 'fecha_registro')
        self.guests_tree = ttk.Treeview(
            parent,
            columns=columns,
            show='headings',
            height=15
        )

        # Configurar columnas
        column_widths = {
            'id': 50,
            'nombre': 150,
            'tipo_id': 80,
            'num_id': 120,
            'telefono': 100,
            'tipo_cliente': 100,
            'fecha_registro': 120
        }

        for col in columns:
            self.guests_tree.heading(col, text=col.capitalize())
            self.guests_tree.column(col, width=column_widths.get(col, 100))

        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.guests_tree.yview)
        self.guests_tree.configure(yscrollcommand=scrollbar.set)

        self.guests_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Vincular selección
        self.guests_tree.bind('<<TreeviewSelect>>', self.on_guest_select)

    def create_guest_details(self, parent):
        """Crear panel de detalles del huésped"""
        self.guest_fields = {}
        row = 0

        # ID (no editable)
        ttk.Label(parent, text="ID: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.guest_fields['id'] = ttk.Entry(parent, width=30, state='readonly')
        self.guest_fields['id'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Nombre completo
        ttk.Label(parent, text="Nombre: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.guest_fields['nombre'] = ttk.Entry(parent, width=30)
        self.guest_fields['nombre'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Tipo identificación
        ttk.Label(parent, text="Tipo: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.guest_fields['tipo_ident'] = ttk.Combobox(
            parent,
            values=["INE", "Pasaporte","RFC", "Licencia", "Otro"],
            width=27,
            state="readonly"
        )
        self.guest_fields['tipo_ident'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Número identificación
        ttk.Label(parent, text="Número ID: ").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.guest_fields['num_ident'] = ttk.Entry(parent, width=30)
        self.guest_fields['num_ident'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Email
        ttk.Label(parent, text="Email:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.guest_fields['email'] = ttk.Entry(parent, width=30)
        self.guest_fields['email'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Teléfono
        ttk.Label(parent, text="Teléfono:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.guest_fields['telefono'] = ttk.Entry(parent, width=30)
        self.guest_fields['telefono'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Tipo cliente
        ttk.Label(parent, text="Tipo Cliente:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.guest_fields['tipo_cliente'] = ttk.Combobox(
            parent,
            values=["Individual", "Corporativo", "Agencia"],
            width=27,
            state="readonly"
        )
        self.guest_fields['tipo_cliente'].grid(row=row, column=1, padx=(10, 0), pady=5)
        self.guest_fields['tipo_cliente'].current(0)
        row += 1

        # Fecha registro (no editable)
        ttk.Label(parent, text="Fecha Registro:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.guest_fields['fecha_registro'] = ttk.Entry(parent, width=30, state='readonly')
        self.guest_fields['fecha_registro'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Historial de estancias
        ttk.Label(parent, text="Historial:").grid(row=row, column=0, sticky=tk.NW, pady=5)
        self.guest_fields['historial'] = tk.Text(parent, width=30, height=5, state='disabled')
        self.guest_fields['historial'].grid(row=row, column=1, padx=(10, 0), pady=5)
        row += 1

        # Botones de acción
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)

        ttk.Button(
            button_frame,
            text="💾 Guardar Cambios",
            command=self.save_guest,
            width=20
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame,
            text="🗑️ Eliminar",
            command=self.delete_guest,
            width=18
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame,
            text="➕ Nuevo Huésped",
            command=self.new_guest,
            width=20
        ).pack(side=tk.LEFT, padx=5)

    # PESTAÑA 5: HABITACIONES (CON GESTIÓN DE ESTADOS) - MODIFICADA
    def create_rooms_tab(self):
        """Crear pestaña de Habitaciones con gestión de estados"""
        self.rooms_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.rooms_tab, text="🛏️Habitaciones")

        # Frame principal
        main_frame = ttk.Frame(self.rooms_tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=11, pady=11)

        # Frame de controles
        control_frame = ttk.LabelFrame(main_frame, text="🎛️ Gestión de Habitaciones", padding="10")
        control_frame.pack(fill=tk.X, pady=(0, 10))

        # Botones de filtro y acción
        buttons_frame = ttk.Frame(control_frame)
        buttons_frame.pack()

        # Botón de refresco (NUEVO)
        ttk.Button(
            buttons_frame,
            text="Refrescar Todo",
            command=self.refresh_rooms_tab,
            width=18
        ).pack(side=tk.LEFT, padx=2)

        # Botones de filtro rápido
        ttk.Button(
            buttons_frame,
            text="Ocupadas",
            command=lambda: self.filter_rooms_by_status('Ocupada'),
            width=15
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            buttons_frame,
            text="En Limpieza",
            command=lambda: self.filter_rooms_by_status('En Limpieza'),
            width=15
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            buttons_frame,
            text="🔧En Mantenimiento",
            command=lambda: self.filter_rooms_by_status('En Mantenimiento'),
            width=20
        ).pack(side=tk.LEFT, padx=2)

        # Frame de visualización
        display_frame = ttk.LabelFrame(main_frame, text="🏨 Planta Hotelera", padding="10")
        display_frame.pack(fill=tk.BOTH, expand=True)

        # Notebook para pisos
        self.rooms_notebook = ttk.Notebook(display_frame)
        self.rooms_notebook.pack(fill=tk.BOTH, expand=True)

        # Cargar vistas de pisos
        self.load_rooms_view()

    # ==============================================
    # MÉTODOS DE FUNCIONALIDAD PRINCIPALES
    # ==============================================

    def load_dashboard_data(self):
        """Cargar datos para el dashboard"""
        try:
            # Obtener estadísticas
            total_rooms = db.execute_query("SELECT COUNT(*) as total FROM habitaciones")[0]['total']
            available_rooms = \
                db.execute_query("SELECT COUNT(*) as total FROM habitaciones WHERE estado = 'Disponible'")[0]['total']
            Ocupada_rooms = db.execute_query(
                "SELECT COUNT(*) as total FROM habitaciones WHERE estado = 'Ocupada'"
            )[0]['total']

            # Calcular ocupación
            occupancy = (Ocupada_rooms / total_rooms * 100) if total_rooms > 0 else 0

            # Obtener check-ins de hoy
            today = datetime.now().strftime('%Y-%m-%d')
            checkins_today = db.execute_query("""
                                              SELECT COUNT(*) as total
                                              FROM reservas
                                              WHERE DATE (fecha_entrada) = %s AND estado = 'Check-in'
                                              """, (today,))[0]['total']

            # Obtener check-outs pendientes
            checkouts_pending = db.execute_query("""
                                                 SELECT COUNT(*) as total
                                                 FROM reservas
                                                 WHERE fecha_salida = %s
                                                   AND estado = 'Check-in'
                                                 """, (today,))[0]['total']

            # Actualizar métricas
            self.metrics['ocupacion'].config(text=f"{occupancy:.1f}%")
            self.metrics['libres'].config(text=str(available_rooms))
            self.metrics['checkins'].config(text=str(checkins_today))
            self.metrics['checkouts'].config(text=str(checkouts_pending))

            # Cargar alertas
            self.load_alerts()

        except Exception as e:
            logger.error(f"Error al cargar datos del dashboard: {e}")

    def load_alerts(self):
        """Cargar alertas del sistema"""
        try:
            # Limpiar alertas anteriores
            for item in self.alerts_tree.get_children():
                self.alerts_tree.delete(item)

            # Alertas de inventario bajo
            low_inventory = db.execute_query("""
                                             SELECT articulo, cantidad, nivel_minimo
                                             FROM inventario
                                             WHERE cantidad <= nivel_minimo
                                             """)

            for item in low_inventory:
                self.alerts_tree.insert('', tk.END, values=(
                    "⚠️ Inventario",
                    f"{item['articulo']} bajo: {item['cantidad']}/{item['nivel_minimo']}",
                    datetime.now().strftime('%d/%m/%Y')
                ))

            # Alertas de habitaciones en mantenimiento prolongado
            maintenance_rooms = db.execute_query("""
                                                 SELECT numero
                                                 FROM habitaciones
                                                 WHERE estado = 'En Mantenimiento'
                                                 """)

            for room in maintenance_rooms:
                self.alerts_tree.insert('', tk.END, values=(
                    "🔧 Mantenimiento",
                    f"Habitación {room['numero']} en mantenimiento",
                    datetime.now().strftime('%d/%m/%Y')
                ))

            # Si no hay alertas
            if not low_inventory and not maintenance_rooms:
                self.alerts_tree.insert('', tk.END, values=(
                    "✅ Todo en orden",
                    "No hay alertas activas",
                    datetime.now().strftime('%d/%m/%Y')
                ))

        except Exception as e:
            logger.error(f"Error al cargar alertas: {e}")

    def search_available_rooms(self):
        """Buscar habitaciones disponibles con filtros"""
        try:
            # Obtener filtros
            piso = self.room_floor_filter.get()
            tipo = self.room_type_filter.get()
            categoria = self.room_category_filter.get()

            # Construir consulta
            query = """
                    SELECT numero, piso, tipo, categoria, tarifa_base, capacidad
                    FROM habitaciones
                    WHERE estado = 'Disponible' \
                    """
            params = []

            if piso != "Todos":
                query += " AND piso = %s"
                params.append(int(piso))

            if tipo != "Todos":
                query += " AND tipo = %s"
                params.append(tipo)

            if categoria != "Todos":
                query += " AND categoria = %s"
                params.append(categoria)

            query += " ORDER BY piso, CAST(numero AS UNSIGNED)"

            # Ejecutar consulta
            rooms = db.execute_query(query, tuple(params) if params else None)

            # Limpiar treeview
            for item in self.rooms_tree.get_children():
                self.rooms_tree.delete(item)

            # Insertar resultados
            for room in rooms:
                self.rooms_tree.insert('', tk.END, values=(
                    room['numero'],
                    room['piso'],
                    room['tipo'],
                    room['categoria'],
                    f"${room['tarifa_base']:.2f}",
                    room['capacidad']
                ))

            # Actualizar contador
            count_label = f"Encontradas: {len(rooms)} habitaciones"
            if hasattr(self, 'room_count_label'):
                self.room_count_label.config(text=count_label)
            else:
                self.room_count_label = ttk.Label(self.checkin_tab, text=count_label, font=("Arial", 9))
                self.room_count_label.pack(side=tk.BOTTOM, pady=5)

        except Exception as e:
            logger.error(f"Error al buscar habitaciones: {e}")
            messagebox.showerror("Error", f"No se pudieron cargar las habitaciones: {e}")

    def on_room_select(self, event):
        """Mostrar detalles de la habitación seleccionada"""
        selection = self.rooms_tree.selection()
        if not selection:
            return

        item = self.rooms_tree.item(selection[0])
        room_data = item['values']

        if room_data:
            info_text = f"""
            Habitación: {room_data[0]}
            Piso: {room_data[1]}
            Tipo: {room_data[2]}
            Categoría: {room_data[3]}
            Tarifa: {room_data[4]} por dia/noche 
            Capacidad: {room_data[5]} personas
            """
            self.room_info_label.config(text=info_text)

    def load_bookings(self):
        """Cargar reservas desde la base de datos"""
        try:
            # Limpiar treeview
            for item in self.bookings_tree.get_children():
                self.bookings_tree.delete(item)

            # Construir consulta con filtros
            query = """
                    SELECT r.id, \
                           h.nombre_completo as huesped, \
                           hab.numero        as habitacion, \
                           r.fecha_entrada, \
                           r.fecha_salida, \
                           r.estado, \
                           r.total, \
                           r.fecha_reserva
                    FROM reservas r
                             JOIN huespedes h ON r.id_huesped = h.id
                             JOIN habitaciones hab ON r.id_habitacion = hab.id
                    WHERE 1 = 1 \
                    """

            params = []

            # Aplicar filtro de estado
            estado = self.booking_status_filter.get()
            if estado != "Todos":
                query += " AND r.estado = %s"
                params.append(estado)

            # Aplicar filtro de fecha desde
            fecha_desde = self.booking_date_from.get()
            if fecha_desde:
                query += " AND r.fecha_entrada >= %s"
                params.append(fecha_desde)

            # Aplicar filtro de fecha hasta
            fecha_hasta = self.booking_date_to.get()
            if fecha_hasta:
                query += " AND r.fecha_salida <= %s"
                params.append(fecha_hasta)

            query += " ORDER BY r.fecha_entrada DESC, r.id DESC"

            # Ejecutar consulta
            reservas = db.execute_query(query, tuple(params) if params else None)

            if not reservas:
                self.bookings_tree.insert('', tk.END, values=("", "No hay reservas", "", "", "", "", "", ""))
                return

            # Insertar resultados
            for reserva in reservas:
                self.bookings_tree.insert('', tk.END, values=(
                    reserva['id'],
                    reserva['huesped'][:20] + "..." if len(reserva['huesped']) > 20 else reserva['huesped'],
                    reserva['habitacion'],
                    reserva['fecha_entrada'].strftime('%d/%m/%Y') if reserva['fecha_entrada'] else '',
                    reserva['fecha_salida'].strftime('%d/%m/%Y') if reserva['fecha_salida'] else '',
                    reserva['estado'],
                    f"${reserva['total']:.2f}" if reserva['total'] else '$0.00',
                    reserva['fecha_reserva'].strftime('%d/%m/%Y %H:%M') if reserva['fecha_reserva'] else ''
                ))

        except Exception as e:
            logger.error(f"Error al cargar reservas: {e}")
            messagebox.showerror("Error", f"No se pudieron cargar las reservas: {e}")

    def show_booking_details(self):
        """Mostrar detalles de la reserva seleccionada"""
        selection = self.bookings_tree.selection()
        if not selection:
            messagebox.showwarning("Selección requerida", "Seleccione una reserva")
            return

        item = self.bookings_tree.item(selection[0])
        booking_id = item['values'][0]

        if not booking_id:
            return

        try:
            # Obtener detalles completos
            query = """
                    SELECT r.*, \
                           h.nombre_completo, \
                           h.tipo_identificacion, \
                           h.numero_identificacion, \
                           h.telefono, \
                           h.email, \
                           h.tipo_cliente, \
                           hab.numero    as habitacion_numero, \
                           hab.tipo      as habitacion_tipo, \
                           hab.categoria as habitacion_categoria, \
                           hab.piso, \
                           hab.tarifa_base
                    FROM reservas r
                             JOIN huespedes h ON r.id_huesped = h.id
                             JOIN habitaciones hab ON r.id_habitacion = hab.id
                    WHERE r.id = %s \
                    """

            result = db.execute_query(query, (booking_id,))

            if result:
                reserva = result[0]

                # Calcular noches
                fecha_entrada = reserva['fecha_entrada']
                fecha_salida = reserva['fecha_salida']
                noches = (fecha_salida - fecha_entrada).days if fecha_entrada and fecha_salida else 0

                detalles = f"""
                📋 DETALLES DE RESERVA #{reserva['id']}
                {'=' * 40}

                👤 HUÉSPED:
                  • Nombre: {reserva['nombre_completo']}
                  • Tipo: {reserva['tipo_cliente']}
                  • ID: {reserva['tipo_identificacion']} - {reserva['numero_identificacion']}
                  • Teléfono: {reserva['telefono']}
                  • Email: {reserva['email']}

                🏨 HABITACIÓN:
                  • Número: {reserva['habitacion_numero']}
                  • Piso: {reserva['piso']}
                  • Tipo: {reserva['habitacion_tipo']}
                  • Categoría: {reserva['habitacion_categoria']}
                  • Tarifa: ${reserva['tarifa_base']:.2f}/noche

                📅 FECHAS:
                  • Entrada: {fecha_entrada.strftime('%d/%m/%Y')}
                  • Salida: {fecha_salida.strftime('%d/%m/%Y')}
                  • Noches: {noches}

                💰 INFORMACIÓN DE PAGO:
                  • Estado: {reserva['estado']}
                  • Total: ${reserva['total']:.2f}
                  • Depósito: ${reserva['deposito']:.2f}

                📝 DETALLES:
                  • Adultos: {reserva['adultos']}
                  • Niños: {reserva['ninos']}
                  • Fecha Reserva: {reserva['fecha_reserva'].strftime('%d/%m/%Y %H:%M')}
                """

                if reserva['requerimientos_especiales']:
                    detalles += f"\n  • Requerimientos: {reserva['requerimientos_especiales']}"

                messagebox.showinfo(f"Reserva #{reserva['id']}", detalles)

        except Exception as e:
            logger.error(f"Error al mostrar detalles: {e}")
            messagebox.showerror("Error", f"No se pudieron cargar los detalles: {e}")

    def modify_booking(self):
        """Modificar una reserva existente (para cambiar fechas)"""
        selection = self.bookings_tree.selection()
        if not selection:
            messagebox.showwarning("Selección requerida", "Seleccione una reserva")
            return

        item = self.bookings_tree.item(selection[0])
        booking_id = item['values'][0]

        if not booking_id:
            return

        # Crear ventana de modificación
        modify_window = tk.Toplevel(self.parent)
        modify_window.title(f"Modificar Reserva {booking_id}")
        modify_window.geometry("500x400")
        modify_window.resizable(False, False)

        # Centrar ventana
        modify_window.update_idletasks()
        width = modify_window.winfo_width()
        height = modify_window.winfo_height()
        x = (modify_window.winfo_screenwidth() // 2) - (width // 2)
        y = (modify_window.winfo_screenheight() // 2) - (height // 2)
        modify_window.geometry(f'{width}x{height}+{x}+{y}')

        try:
            # Obtener datos de la reserva
            query = """
                    SELECT r.id, \
                           r.fecha_entrada, \
                           r.fecha_salida, \
                           r.adultos, \
                           r.ninos, \
                           r.requerimientos_especiales, \
                           h.nombre_completo, \
                           hab.numero as habitacion, \
                           hab.tarifa_base
                    FROM reservas r
                             JOIN huespedes h ON r.id_huesped = h.id
                             JOIN habitaciones hab ON r.id_habitacion = hab.id
                    WHERE r.id = %s \
                    """

            result = db.execute_query(query, (booking_id,))

            if not result:
                messagebox.showerror("Error", "Reserva no encontrada")
                modify_window.destroy()
                return

            reserva = result[0]

            # Frame principal
            main_frame = ttk.Frame(modify_window, padding="20")
            main_frame.pack(fill=tk.BOTH, expand=True)

            # Título
            ttk.Label(
                main_frame,
                text=f"Modificar Reserva #{booking_id}",
                font=("Arial", 14, "bold")
            ).grid(row=0, column=0, columnspan=2, pady=(0, 20))

            row = 1

            # Huésped (solo lectura)
            ttk.Label(main_frame, text="Huésped:").grid(row=row, column=0, sticky=tk.W, pady=5)
            ttk.Label(main_frame, text=reserva['nombre_completo'], font=("Arial", 10, "bold")).grid(
                row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
            row += 1

            # Habitación (solo lectura)
            ttk.Label(main_frame, text="Habitación:").grid(row=row, column=0, sticky=tk.W, pady=5)
            ttk.Label(main_frame, text=reserva['habitacion'], font=("Arial", 10, "bold")).grid(
                row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
            row += 1

            # Tarifa (solo lectura)
            ttk.Label(main_frame, text="Tarifa por noche:").grid(row=row, column=0, sticky=tk.W, pady=5)
            ttk.Label(main_frame, text=f"${reserva['tarifa_base']:.2f}", font=("Arial", 10, "bold")).grid(
                row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
            row += 1

            # Fecha de entrada (editable)
            ttk.Label(main_frame, text="Nueva fecha entrada: ").grid(row=row, column=0, sticky=tk.W, pady=5)
            fecha_entrada_entry = ttk.Entry(main_frame, width=15)
            fecha_entrada_entry.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
            fecha_entrada_entry.insert(0, reserva['fecha_entrada'].strftime('%Y-%m-%d'))
            row += 1

            # Fecha de salida (editable)
            ttk.Label(main_frame, text="Nueva fecha salida: ").grid(row=row, column=0, sticky=tk.W, pady=5)
            fecha_salida_entry = ttk.Entry(main_frame, width=15)
            fecha_salida_entry.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
            fecha_salida_entry.insert(0, reserva['fecha_salida'].strftime('%Y-%m-%d'))
            row += 1

            # Adultos (editable)
            ttk.Label(main_frame, text="Adultos:").grid(row=row, column=0, sticky=tk.W, pady=5)
            adultos_spinbox = tk.Spinbox(main_frame, from_=1, to=10, width=10)
            adultos_spinbox.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
            adultos_spinbox.delete(0, tk.END)
            adultos_spinbox.insert(0, str(reserva['adultos']))
            row += 1

            # Niños (editable)
            ttk.Label(main_frame, text="Niños:").grid(row=row, column=0, sticky=tk.W, pady=5)
            ninos_spinbox = tk.Spinbox(main_frame, from_=0, to=10, width=10)
            ninos_spinbox.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
            ninos_spinbox.delete(0, tk.END)
            ninos_spinbox.insert(0, str(reserva['ninos']))
            row += 1

            # Requerimientos especiales
            ttk.Label(main_frame, text="Requerimientos:").grid(row=row, column=0, sticky=tk.NW, pady=5)
            requerimientos_text = tk.Text(main_frame, width=30, height=4)
            requerimientos_text.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
            if reserva['requerimientos_especiales']:
                requerimientos_text.insert('1.0', reserva['requerimientos_especiales'])
            row += 1

            # Botón para calcular nuevo total
            def calcular_nuevo_total():
                try:
                    nueva_entrada = fecha_entrada_entry.get()
                    nueva_salida = fecha_salida_entry.get()

                    nueva_entrada_dt = datetime.strptime(nueva_entrada, '%Y-%m-%d')
                    nueva_salida_dt = datetime.strptime(nueva_salida, '%Y-%m-%d')

                    if nueva_salida_dt <= nueva_entrada_dt:
                        messagebox.showwarning("Fechas inválidas", "La salida debe ser posterior a la entrada")
                        return

                    noches = (nueva_salida_dt - nueva_entrada_dt).days
                    nuevo_total = reserva['tarifa_base'] * noches

                    messagebox.showinfo("Nuevo cálculo",
                                        f"Noches: {noches}\n"
                                        f"Total nuevo: ${nuevo_total:.2f}\n"
                                        f"Total anterior: ${reserva['tarifa_base'] * ((reserva['fecha_salida'] - reserva['fecha_entrada']).days):.2f}")

                except ValueError:
                    messagebox.showerror("Error", "Formato de fecha inválido (AAAA-MM-DD)")

            ttk.Button(
                main_frame,
                text="📅 Calcular Nuevo Total",
                command=calcular_nuevo_total,
                width=20
            ).grid(row=row, column=0, columnspan=2, pady=10)
            row += 1

            # Botones de acción
            button_frame = ttk.Frame(main_frame)
            button_frame.grid(row=row, column=0, columnspan=2, pady=20)

            def guardar_cambios():
                try:
                    # Validar fechas
                    nueva_entrada = fecha_entrada_entry.get()
                    nueva_salida = fecha_salida_entry.get()

                    nueva_entrada_dt = datetime.strptime(nueva_entrada, '%Y-%m-%d')
                    nueva_salida_dt = datetime.strptime(nueva_salida, '%Y-%m-%d')

                    if nueva_salida_dt <= nueva_entrada_dt:
                        messagebox.showwarning("Fechas inválidas",
                                               "La fecha de salida debe ser posterior a la de entrada")
                        return

                    # Calcular nuevo total
                    noches = (nueva_salida_dt - nueva_entrada_dt).days
                    nuevo_total = reserva['tarifa_base'] * noches

                    # Actualizar reserva
                    update_query = """
                                   UPDATE reservas
                                   SET fecha_entrada             = %s,
                                       fecha_salida              = %s,
                                       adultos                   = %s,
                                       ninos                     = %s,
                                       requerimientos_especiales = %s,
                                       total                     = %s
                                   WHERE id = %s \
                                   """

                    nuevos_requerimientos = requerimientos_text.get('1.0', tk.END).strip()

                    db.execute_query(update_query, (
                        nueva_entrada,
                        nueva_salida,
                        int(adultos_spinbox.get()),
                        int(ninos_spinbox.get()),
                        nuevos_requerimientos,
                        nuevo_total,
                        booking_id
                    ))

                    messagebox.showinfo("✅ Actualizado",
                                        f"Reserva #{booking_id} actualizada\n"
                                        f"Nuevas fechas: {nueva_entrada} a {nueva_salida}\n"
                                        f"Noches: {noches}\n"
                                        f"Nuevo total: ${nuevo_total:.2f}")

                    modify_window.destroy()
                    self.load_bookings()

                except ValueError as e:
                    logger.error(f"Error de formato: {e}")
                    messagebox.showerror("Error", "Formato de fecha inválido (AAAA-MM-DD)")
                except Exception as e:
                    logger.error(f"Error al actualizar: {e}")
                    messagebox.showerror("Error", f"No se pudo actualizar: {e}")

            def cancelar():
                modify_window.destroy()

            ttk.Button(
                button_frame,
                text="💾 Guardar Cambios",
                command=guardar_cambios,
                width=15
            ).pack(side=tk.LEFT, padx=5)

            ttk.Button(
                button_frame,
                text="❌ Cancelar",
                command=cancelar,
                width=15
            ).pack(side=tk.LEFT, padx=5)

        except Exception as e:
            logger.error(f"Error al cargar datos de modificación: {e}")
            messagebox.showerror("Error", f"No se pudieron cargar los datos: {e}")
            modify_window.destroy()

    def cancel_booking(self):
        """Cancelar reserva seleccionada"""
        selection = self.bookings_tree.selection()
        if not selection:
            messagebox.showwarning("Selección requerida", "Seleccione una reserva")
            return

        item = self.bookings_tree.item(selection[0])
        booking_id = item['values'][0]
        estado_actual = item['values'][5]

        if not booking_id:
            return

        if estado_actual == 'Cancelada':
            messagebox.showwarning("Ya cancelada", "Esta reserva ya está cancelada")
            return

        if estado_actual == 'Check-out':
            messagebox.showwarning("No cancelable", "No se puede cancelar una reserva con check-out")
            return

        if messagebox.askyesno("Confirmar Cancelación",
                               f"¿Cancelar la reserva #{booking_id}?"):
            try:
                # Obtener habitación para liberarla si está en check-in
                if estado_actual == 'Check-in':
                    query = """
                            SELECT hab.numero
                            FROM reservas r
                                     JOIN habitaciones hab ON r.id_habitacion = hab.id
                            WHERE r.id = %s \
                            """
                    result = db.execute_query(query, (booking_id,))

                    if result:
                        habitacion_numero = result[0]['numero']

                        # Liberar habitación (poner en estado Disponible)
                        update_query = "UPDATE habitaciones SET estado = 'Disponible' WHERE numero = %s"
                        db.execute_query(update_query, (habitacion_numero,))

                # Cancelar reserva
                cancel_query = "UPDATE reservas SET estado = 'Cancelada' WHERE id = %s"
                db.execute_query(cancel_query, (booking_id,))

                messagebox.showinfo("✅ Cancelada", "Reserva cancelada exitosamente")
                self.load_bookings()

            except Exception as e:
                logger.error(f"Error al cancelar: {e}")
                messagebox.showerror("Error", f"No se pudo cancelar: {e}")

    def new_booking(self):
        """Crear nueva reserva desde cero"""
        messagebox.showinfo("Nueva Reserva",
                            "Para crear una nueva reserva, use la opción de Check-in\n"
                            "o contacte al administrador para funcionalidad avanzada.")

    def export_bookings(self):
        """Exportar reservas a archivo"""
        try:
            # Pedir ubicación para guardar
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=f"reservas_{datetime.now().strftime('%Y%m%d')}.txt"
            )

            if filename:
                # Obtener todas las reservas
                query = """
                        SELECT r.id, \
                               h.nombre_completo, \
                               hab.numero as habitacion, \
                               r.fecha_entrada, \
                               r.fecha_salida, \
                               r.estado, \
                               r.total
                        FROM reservas r
                                 JOIN huespedes h ON r.id_huesped = h.id
                                 JOIN habitaciones hab ON r.id_habitacion = hab.id
                        ORDER BY r.fecha_entrada DESC \
                        """

                reservas = db.execute_query(query)

                # Crear contenido
                contenido = "REPORTE DE RESERVAS - HOTEL SANTA FÉ\n"
                contenido += f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
                contenido += "-" * 60 + "\n\n"

                for res in reservas:
                    contenido += f"ID: {res['id']}\n"
                    contenido += f"Huésped: {res['nombre_completo']}\n"
                    contenido += f"Habitación: {res['habitacion']}\n"
                    contenido += f"Entrada: {res['fecha_entrada'].strftime('%d/%m/%Y')}\n"
                    contenido += f"Salida: {res['fecha_salida'].strftime('%d/%m/%Y')}\n"
                    contenido += f"Estado: {res['estado']}\n"
                    contenido += f"Total: ${res['total']:.2f}\n"
                    contenido += "-" * 40 + "\n"

                # Guardar archivo
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(contenido)

                messagebox.showinfo("✅ Exportado", f"Reporte guardado en:\n{filename}")

        except Exception as e:
            logger.error(f"Error al exportar: {e}")
            messagebox.showerror("Error", f"No se pudo exportar: {e}")

    def load_guests(self):
        """Cargar lista de huéspedes"""
        try:
            # Limpiar treeview
            for item in self.guests_tree.get_children():
                self.guests_tree.delete(item)

            # Obtener huéspedes
            query = """
                    SELECT id, \
                           nombre_completo, \
                           tipo_identificacion,
                           numero_identificacion, \
                           telefono, \
                           tipo_cliente, \
                           fecha_registro
                    FROM huespedes
                    ORDER BY fecha_registro DESC LIMIT 100 \
                    """

            guests = db.execute_query(query)

            if not guests:
                self.guests_tree.insert('', tk.END, values=("", "No hay huéspedes", "", "", "", "", ""))
                return

            # Insertar resultados
            for guest in guests:
                self.guests_tree.insert('', tk.END, values=(
                    guest['id'],
                    guest['nombre_completo'][:25] + "..." if len(guest['nombre_completo']) > 25 else guest[
                        'nombre_completo'],
                    guest['tipo_identificacion'],
                    guest['numero_identificacion'],
                    guest['telefono'] if guest['telefono'] else "",
                    guest['tipo_cliente'],
                    guest['fecha_registro'].strftime('%d/%m/%Y') if guest['fecha_registro'] else ""
                ))

        except Exception as e:
            logger.error(f"Error al cargar huéspedes: {e}")

    def search_guests(self):
        """Buscar huéspedes"""
        term = self.guest_search_entry.get().strip()
        if not term:
            self.load_guests()
            return

        try:
            # Limpiar treeview
            for item in self.guests_tree.get_children():
                self.guests_tree.delete(item)

            # Buscar huéspedes
            query = """
                    SELECT id, \
                           nombre_completo, \
                           tipo_identificacion,
                           numero_identificacion, \
                           telefono, \
                           tipo_cliente, \
                           fecha_registro
                    FROM huespedes
                    WHERE nombre_completo LIKE %s
                       OR numero_identificacion LIKE %s
                       OR telefono LIKE %s
                    ORDER BY fecha_registro DESC \
                    """

            search_term = f"%{term}%"
            guests = db.execute_query(query, (search_term, search_term, search_term))

            if not guests:
                self.guests_tree.insert('', tk.END, values=("", "No se encontraron huéspedes", "", "", "", "", ""))
                return

            # Insertar resultados
            for guest in guests:
                self.guests_tree.insert('', tk.END, values=(
                    guest['id'],
                    guest['nombre_completo'][:25] + "..." if len(guest['nombre_completo']) > 25 else guest[
                        'nombre_completo'],
                    guest['tipo_identificacion'],
                    guest['numero_identificacion'],
                    guest['telefono'] if guest['telefono'] else "",
                    guest['tipo_cliente'],
                    guest['fecha_registro'].strftime('%d/%m/%Y') if guest['fecha_registro'] else ""
                ))

        except Exception as e:
            logger.error(f"Error al buscar huéspedes: {e}")

    def on_guest_select(self, event):
        """Mostrar detalles del huésped seleccionado"""
        selection = self.guests_tree.selection()
        if not selection:
            return

        item = self.guests_tree.item(selection[0])
        guest_id = item['values'][0]

        if not guest_id:
            return

        try:
            # Obtener detalles del huésped
            query = """
                    SELECT * \
                    FROM huespedes \
                    WHERE id = %s \
                    """

            result = db.execute_query(query, (guest_id,))

            if result:
                guest = result[0]

                # Actualizar campos
                for key, widget in self.guest_fields.items():
                    if key in guest and guest[key] is not None:
                        if isinstance(widget, ttk.Entry):
                            widget.config(state='normal')
                            widget.delete(0, tk.END)
                            widget.insert(0, str(guest[key]))
                            if key in ['id', 'fecha_registro']:
                                widget.config(state='readonly')
                        elif isinstance(widget, ttk.Combobox):
                            widget.set(guest[key])
                        elif isinstance(widget, tk.Text):
                            widget.config(state='normal')
                            widget.delete('1.0', tk.END)
                            if guest.get('historial_estancias'):
                                widget.insert('1.0', guest['historial_estancias'])
                            widget.config(state='disabled')

        except Exception as e:
            logger.error(f"Error al cargar detalles del huésped: {e}")

    def save_guest(self):
        """Guardar cambios en huésped"""
        guest_id = self.guest_fields['id'].get()

        if not guest_id:
            messagebox.showwarning("Sin selección", "Seleccione un huésped primero")
            return

        try:
            # Obtener datos
            nombre = self.guest_fields['nombre'].get().strip()
            tipo_ident = self.guest_fields['tipo_ident'].get()
            num_ident = self.guest_fields['num_ident'].get().strip()
            email = self.guest_fields['email'].get().strip()
            telefono = self.guest_fields['telefono'].get().strip()
            tipo_cliente = self.guest_fields['tipo_cliente'].get()

            # Validar
            if not nombre or not tipo_ident or not num_ident:
                messagebox.showwarning("Campos requeridos", "Nombre, tipo ID y número ID son obligatorios")
                return

            # Actualizar huésped
            query = """
                    UPDATE huespedes
                    SET nombre_completo       = %s,
                        tipo_identificacion   = %s,
                        numero_identificacion = %s,
                        email                 = %s,
                        telefono              = %s,
                        tipo_cliente          = %s
                    WHERE id = %s \
                    """

            db.execute_query(query, (nombre, tipo_ident, num_ident, email, telefono, tipo_cliente, guest_id))

            messagebox.showinfo("✅ Guardado", "Datos del huésped actualizados")
            self.load_guests()

        except Exception as e:
            logger.error(f"Error al guardar huésped: {e}")
            messagebox.showerror("Error", f"No se pudo guardar: {e}")

    def delete_guest(self):
        """Eliminar huésped seleccionado"""
        guest_id = self.guest_fields['id'].get()

        if not guest_id:
            messagebox.showwarning("Sin selección", "Seleccione un huésped primero")
            return

        # Verificar si tiene reservas activas
        try:
            query = """
                    SELECT COUNT(*) as count \
                    FROM reservas
                    WHERE id_huesped = %s AND estado IN ('Check-in', 'Confirmada') \
                    """
            result = db.execute_query(query, (guest_id,))

            if result[0]['count'] > 0:
                messagebox.showwarning("No se puede eliminar",
                                       "Este huésped tiene reservas activas")
                return
        except:
            pass

        if messagebox.askyesno("Confirmar eliminación",
                               f"¿Eliminar huésped ID {guest_id}?\n\n"
                               "Esta acción no se puede deshacer."):
            try:
                delete_query = "DELETE FROM huespedes WHERE id = %s"
                db.execute_query(delete_query, (guest_id,))

                messagebox.showinfo("✅ Eliminado", "Huésped eliminado")
                self.new_guest()  # Limpiar formulario
                self.load_guests()

            except Exception as e:
                logger.error(f"Error al eliminar huésped: {e}")
                messagebox.showerror("Error", f"No se pudo eliminar: {e}")

    def new_guest(self):
        """Preparar formulario para nuevo huésped"""
        for key, widget in self.guest_fields.items():
            if isinstance(widget, ttk.Entry):
                widget.config(state='normal')
                widget.delete(0, tk.END)
                if key in ['id', 'fecha_registro']:
                    widget.config(state='readonly')
            elif isinstance(widget, ttk.Combobox):
                if key == 'tipo_ident':
                    widget.set('')
                elif key == 'tipo_cliente':
                    widget.current(0)
            elif isinstance(widget, tk.Text):
                widget.config(state='normal')
                widget.delete('1.0', tk.END)
                widget.config(state='disabled')

    # ==============================================
    # GESTIÓN DE HABITACIONES - MÉTODOS MEJORADOS
    # ==============================================

    def load_rooms_view(self):
        """Cargar la vista de habitaciones para ambos pisos"""
        # Limpiar pestañas existentes
        for tab in self.rooms_notebook.tabs():
            self.rooms_notebook.forget(tab)

        # Piso 2
        piso2_frame = ttk.Frame(self.rooms_notebook)
        self.rooms_notebook.add(piso2_frame, text="🏢 Piso 2 - Estándar")
        self.create_floor_display(piso2_frame, 2)

        # Piso 3
        piso3_frame = ttk.Frame(self.rooms_notebook)
        self.rooms_notebook.add(piso3_frame, text="🏢 Piso 3 - Lujo")
        self.create_floor_display(piso3_frame, 3)

    def create_floor_display(self, parent, piso):
        """Crear visualización de un piso con botones interactivos"""
        try:
            # Obtener habitaciones del piso
            query = """
                    SELECT id, \
                           numero, \
                           tipo, \
                           categoria, \
                           estado, \
                           tarifa_base, \
                           piso, \
                           capacidad
                    FROM habitaciones
                    WHERE piso = %s
                    ORDER BY CAST(numero AS UNSIGNED) \
                    """
            rooms = db.execute_query(query, (piso,))

            # Frame para contener todas las habitaciones
            rooms_container = ttk.Frame(parent)
            rooms_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            # Crear 5 columnas
            col_count = 5
            for i, room in enumerate(rooms):
                row = i // col_count
                col = i % col_count

                # Determinar color según estado
                color_map = {
                    'Disponible': ('#27ae60', 'white'),  # Verde
                    'Ocupada': ('#e74c3c', 'white'),  # Rojo
                    'En Limpieza': ('#f39c12', 'white'),  # Naranja
                    'En Mantenimiento': ('#7f8c8d', 'white')  # Gris
                }

                bg_color, fg_color = color_map.get(room['estado'], ('#bdc3c7', 'black'))

                # Crear frame para cada habitación
                room_frame = ttk.Frame(rooms_container, relief=tk.RAISED, borderwidth=2)
                room_frame.grid(row=row, column=col, padx=8, pady=8, sticky=(tk.W, tk.E, tk.N, tk.S))

                # Número de habitación (grande)
                room_number_label = tk.Label(
                    room_frame,
                    text=f"🏨 {room['numero']}",
                    font=("Arial", 14, "bold"),
                    bg=bg_color,
                    fg=fg_color
                )
                room_number_label.pack(fill=tk.X, padx=5, pady=(5, 2))

                # Tipo y categoría
                type_label = tk.Label(
                    room_frame,
                    text=f"{room['tipo']} - {room['categoria']}",
                    font=("Arial", 10),
                    bg=bg_color,
                    fg=fg_color
                )
                type_label.pack(fill=tk.X, padx=5, pady=2)

                # Estado
                status_label = tk.Label(
                    room_frame,
                    text=f"Estado: {room['estado']}",
                    font=("Arial", 10, "bold"),
                    bg=bg_color,
                    fg=fg_color
                )
                status_label.pack(fill=tk.X, padx=5, pady=2)

                # Tarifa
                rate_label = tk.Label(
                    room_frame,
                    text=f"${room['tarifa_base']}/noche",
                    font=("Arial", 9),
                    bg=bg_color,
                    fg=fg_color
                )
                rate_label.pack(fill=tk.X, padx=5, pady=(2, 5))

                # Botón para cambiar estado
                change_btn = tk.Button(
                    room_frame,
                    text="Cambiar Estado",
                    command=lambda r=room: self.change_room_status(r),
                    bg='#3498db',
                    fg='white',
                    font=("Arial", 9),
                    cursor="hand2",
                    relief=tk.RAISED,
                    borderwidth=2
                )
                change_btn.pack(fill=tk.X, padx=5, pady=(0, 5))

                # Configurar pesos para que se expandan uniformemente
                rooms_container.grid_columnconfigure(col, weight=1)
                rooms_container.grid_rowconfigure(row, weight=1)

        except Exception as e:
            logger.error(f"Error al cargar piso {piso}: {e}")
            error_label = ttk.Label(parent, text=f"Error: {e}", foreground="red")
            error_label.pack(pady=20)

    def change_room_status(self, room):
        """Cambiar el estado de una habitación - VERSIÓN MEJORADA"""
        status_window = tk.Toplevel(self.parent)
        status_window.title(f"Cambiar Estado - Habitación {room['numero']}")
        status_window.geometry("600x450")
        status_window.resizable(False, False)

        # Centrar ventana
        status_window.update_idletasks()
        width = status_window.winfo_width()
        height = status_window.winfo_height()
        x = (status_window.winfo_screenwidth() // 2) - (width // 2)
        y = (status_window.winfo_screenheight() // 2) - (height // 2)
        status_window.geometry(f'{width}x{height}+{x}+{y}')

        # Frame principal
        main_frame = ttk.Frame(status_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Información de la habitación
        info_text = f"""
        🏨 HABITACIÓN: {room['numero']}
        PISO: {room['piso']}
        ESTADO ACTUAL: {room['estado']}
        """

        ttk.Label(
            main_frame,
            text=info_text,
            font=("Arial", 11),
            justify=tk.LEFT
        ).pack(pady=(0, 20))

        # Seleccionar nuevo estado
        ttk.Label(main_frame, text="Nuevo estado:", font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(10, 5))

        self.new_status_var = tk.StringVar(value=room['estado'])

        # Crear radio buttons para cada estado
        estados = [
            (" Disponible", "Disponible"),
            (" 🔴 Ocupada", "Ocupada"),
            (" 🟡 En Limpieza", "En Limpieza"),
            (" 🔧En Mantenimiento", "En Mantenimiento")
        ]

        for text, value in estados:
            rb = ttk.Radiobutton(
                main_frame,
                text=text,
                variable=self.new_status_var,
                value=value
            )
            rb.pack(anchor=tk.W, pady=2)

        # Motivo del cambio (opcional)
        ttk.Label(main_frame, text="Motivo:", font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(15, 5))
        motivo_entry = ttk.Entry(main_frame, width=25)
        motivo_entry.pack(fill=tk.X, pady=(0, 20))
        motivo_entry.insert(0, f"Actualización - {datetime.now().strftime('%Y-%m-%d %H:%M')}")

        # Botones de acción
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))

        def aplicar_cambio():
            nuevo_estado = self.new_status_var.get()
            motivo = motivo_entry.get().strip() or "Cambio manual de estado"

            if nuevo_estado == room['estado']:
                messagebox.showinfo("Sin cambios", "No se cambió el estado")
                status_window.destroy()
                return

            try:
                # Actualizar estado en la base de datos
                update_query = "UPDATE habitaciones SET estado = %s WHERE id = %s"
                db.execute_query(update_query, (nuevo_estado, room['id']))

                # Registrar el cambio en el log (si la tabla existe)
                try:
                    log_query = """
                                INSERT INTO logs_habitaciones
                                    (id_habitacion, estado_anterior, estado_nuevo, motivo, fecha_cambio)
                                VALUES (%s, %s, %s, %s, NOW()) \
                                """
                    db.execute_query(log_query, (room['id'], room['estado'], nuevo_estado, motivo))
                except Exception as log_error:
                    logger.warning(f"No se pudo registrar el log: {log_error}")
                    # Continuar sin el log si la tabla no existe

                messagebox.showinfo(" Éxito",
                                    f"Estado de habitación {room['numero']} cambiado:\n"
                                    f"De: {room['estado']}\n"
                                    f"A: {nuevo_estado}")

                status_window.destroy()

                # Actualizar todas las vistas relevantes
                self.refresh_rooms_tab()  # Recargar vista de habitaciones
                self.load_dashboard_data()  # Actualizar métricas del dashboard
                self.search_available_rooms()  # Actualizar lista en check-in

                # Si la habitación ahora está disponible, actualizar búsqueda
                if nuevo_estado == 'Disponible':
                    self.search_available_rooms()

            except Exception as e:
                logger.error(f"Error al cambiar estado: {e}")
                messagebox.showerror("Error", f"No se pudo cambiar el estado: {e}")

        def cancelar():
            status_window.destroy()

        ttk.Button(
            button_frame,
            text="Aplicar Cambio",
            command=aplicar_cambio,
            width=18
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame,
            text="❌ Cancelar",
            command=cancelar,
            width=18
        ).pack(side=tk.RIGHT, padx=5)

    def filter_rooms_by_status(self, estado):
        """Filtrar habitaciones por estado específico"""
        try:
            # Limpiar pestañas existentes
            for tab in self.rooms_notebook.tabs():
                self.rooms_notebook.forget(tab)

            # Crear frame para habitaciones filtradas
            filtered_frame = ttk.Frame(self.rooms_notebook)
            self.rooms_notebook.add(filtered_frame, text=f"Filtrado: {estado}")

            # Obtener habitaciones con este estado
            query = """
                    SELECT id, \
                           numero, \
                           tipo, \
                           categoria, \
                           estado, \
                           tarifa_base, \
                           piso, \
                           capacidad
                    FROM habitaciones
                    WHERE estado = %s
                    ORDER BY piso, CAST(numero AS UNSIGNED) \
                    """

            rooms = db.execute_query(query, (estado,))

            if not rooms:
                ttk.Label(
                    filtered_frame,
                    text=f"No hay habitaciones '{estado}'",
                    font=("Arial", 12)
                ).pack(pady=50)
                return

            # Frame contenedor
            container = ttk.Frame(filtered_frame)
            container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            # Mostrar habitaciones
            col_count = 5
            for i, room in enumerate(rooms):
                row = i // col_count
                col = i % col_count

                # Determinar color
                color_map = {
                    'Disponible': ('#27ae60', 'white'),
                    'Ocupada': ('#e74c3c', 'white'),
                    'En Limpieza': ('#f39c12', 'white'),
                    'En Mantenimiento': ('#7f8c8d', 'white')
                }

                bg_color, fg_color = color_map.get(room['estado'], ('#bdc3c7', 'black'))

                # Frame para cada habitación
                room_frame = ttk.Frame(container, relief=tk.RAISED, borderwidth=2)
                room_frame.grid(row=row, column=col, padx=8, pady=8)

                # Información de la habitación
                info_text = f"""🏨 {room['numero']}
Piso {room['piso']}
{room['tipo']}
{room['categoria']}
${room['tarifa_base']}"""

                room_label = tk.Label(
                    room_frame,
                    text=info_text,
                    bg=bg_color,
                    fg=fg_color,
                    font=("Arial", 10),
                    padx=10,
                    pady=10
                )
                room_label.pack()

                # Botón para cambiar estado
                change_btn = tk.Button(
                    room_frame,
                    text="🔄 Cambiar",
                    command=lambda r=room: self.change_room_status(r),
                    bg='#3498db',
                    fg='white',
                    font=("Arial", 9),
                    cursor="hand2"
                )
                change_btn.pack(fill=tk.X, padx=5, pady=(0, 5))

        except Exception as e:
            logger.error(f"Error al filtrar habitaciones: {e}")
            messagebox.showerror("Error", f"No se pudieron filtrar las habitaciones: {e}")

    # ==============================================
    # NUEVO REFRESCAR PESTAÑA DE HABITACIONES
    # ==============================================

    def refresh_rooms_tab(self):
        """Refrescar toda la pestaña de habitaciones"""
        # Guardar la pestaña actualmente seleccionada
        if self.rooms_notebook.tabs():
            current_tab = self.rooms_notebook.index(self.rooms_notebook.select())
        else:
            current_tab = 0

        # Recargar vista completa
        self.load_rooms_view()

        # Restaurar la pestaña seleccionada
        if self.rooms_notebook.tabs() and current_tab < len(self.rooms_notebook.tabs()):
            self.rooms_notebook.select(current_tab)

    # ==============================================
    # MÉTODOS AUXILIARES
    # ==============================================

    def generate_report(self):
        """Generar reporte del sistema"""
        try:
            # Obtener datos para el reporte
            total_habitaciones = db.execute_query("SELECT COUNT(*) as total FROM habitaciones")[0]['total']
            habitaciones_disponibles = \
                db.execute_query("SELECT COUNT(*) as total FROM habitaciones WHERE estado = 'Disponible'")[0]['total']
            habitaciones_ocupadas = \
                db.execute_query("SELECT COUNT(*) as total FROM habitaciones WHERE estado = 'Ocupada'")[0]['total']

            total_huespedes = db.execute_query("SELECT COUNT(*) as total FROM huespedes")[0]['total']
            total_reservas = db.execute_query("SELECT COUNT(*) as total FROM reservas")[0]['total']

            # Obtener ingresos del día
            hoy = datetime.now().strftime('%Y-%m-%d')
            ingresos_hoy = db.execute_query("""
                                            SELECT COALESCE(SUM(total), 0) as total
                                            FROM facturas
                                            WHERE DATE (fecha_emision) = %s AND estatus = 'Pagada'
                                            """, (hoy,))[0]['total']

            # Crear contenido del reporte
            reporte = f"""
            📊 REPORTE DEL DÍA - HOTEL SANTA FÉ
            {'-' * 50}
            Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
            {'=' * 50}

            🏨 HABITACIONES:
              • Total: {total_habitaciones}
              • Disponibles: {habitaciones_disponibles}
              • Ocupadas: {habitaciones_ocupadas}
              • En limpieza/mantenimiento: {total_habitaciones - habitaciones_disponibles - habitaciones_ocupadas}

            👥 HUÉSPEDES:
              • Total registrados: {total_huespedes}

            📅 RESERVAS:
              • Total reservas: {total_reservas}

            💰 INGRESOS:
              • Hoy ({hoy}): ${ingresos_hoy:.2f}

            🚨 ESTADO DEL SISTEMA:
              • Base de datos: Conectada
              • Usuarios activos: 1
              • Última actualización: {datetime.now().strftime('%H:%M:%S')}
            """

            # Mostrar reporte
            report_window = tk.Toplevel(self.parent)
            report_window.title("📊 Reporte del Sistema")
            report_window.geometry("500x500")

            text_widget = tk.Text(report_window, wrap=tk.WORD, font=("Courier", 10))
            text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            text_widget.insert('1.0', reporte)
            text_widget.config(state='disabled')

            # Botón para guardar
            ttk.Button(
                report_window,
                text="💾 Guardar Reporte",
                command=lambda: self.save_report(reporte),
                width=20
            ).pack(pady=10)

        except Exception as e:
            logger.error(f"Error al generar reporte: {e}")
            messagebox.showerror("Error", f"No se pudo generar el reporte: {e}")

    def save_report(self, reporte):
        """Guardar reporte en archivo"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                initialfile=f"reporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            )

            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(reporte)

                messagebox.showinfo("✅ Guardado", f"Reporte guardado en:\n{filename}")

        except Exception as e:
            logger.error(f"Error al guardar reporte: {e}")
            messagebox.showerror("Error", f"No se pudo guardar el reporte: {e}")

    def show_checkin_tab(self):
        """Mostrar pestaña de Check-in"""
        self.notebook.select(self.checkin_tab)

    def show_booking_tab(self):
        """Mostrar pestaña de Reservas"""
        self.notebook.select(self.booking_tab)

    def show_rooms_tab(self):
        """Mostrar pestaña de Habitaciones"""
        self.notebook.select(self.rooms_tab)