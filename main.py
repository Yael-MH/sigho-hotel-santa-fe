
import tkinter as tk
from tkinter import ttk, messagebox
import logging
import sys
import os

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hotel_system.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Intentar importar módulos
try:
    from modules.auth_module import LoginWindow
    from database.db_connection import db
    import config

    # Verificar conexión a la base de datos
    if not db.connection or not db.connection.is_connected():
        messagebox.showerror(
            "Error de Conexión",
            "No se pudo conectar a la base de datos.\n\n"
            "Por favor verifica:\n"
            "1. Que MySQL esté instalado y corriendo\n"
            "2. Que la base de datos 'hotel_santa_fe' exista\n"
            "3. Los datos en config.py son correctos\n\n"
            f"Configuración actual:\n"
            f"Host: {config.DB_HOST}\n"
            f"Usuario: {config.DB_USER}\n"
            f"Base de datos: {config.DB_NAME}"
        )
        sys.exit(1)

except ImportError as e:
    messagebox.showerror("Error de Importación", f"No se pudieron importar módulos: {e}")
    sys.exit(1)
except Exception as e:
    messagebox.showerror("Error", f"Error inicial: {e}")
    sys.exit(1)

class HotelManagementSystem:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_window()
        self.show_login()

    def setup_window(self):
        """Configurar la ventana principal"""
        self.root.title(f"{config.APP_NAME} v{config.APP_VERSION}")
        self.root.geometry("1000x650")
        self.root.minsize(900, 600)

        # Centrar ventana
        self.center_window()

        # Configurar protocolo de cierre
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Configurar estilo
        self.setup_styles()

    def setup_styles(self):
        """Configurar estilos visuales"""
        style = ttk.Style()
        style.theme_use('clam')

        # Configurar colores
        style.configure('Primary.TButton',
                        background=config.THEME_COLORS['primary'],
                        foreground='white',
                        font=('Arial', 10))

        style.configure('Success.TButton',
                        background=config.THEME_COLORS['success'],
                        foreground='white')

    def center_window(self):
        """Centrar ventana en pantalla"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def show_login(self):
        """Mostrar ventana de login"""
        LoginWindow(self.root, self.on_login_success)

    def on_login_success(self, user_info):
        """Callback cuando login es exitoso"""
        logger.info(f"Usuario autenticado: {user_info['username']}")

        # Cerrar ventana de login
        for widget in self.root.winfo_children():
            widget.destroy()

        # Mostrar interfaz según rol
        self.show_main_interface(user_info)

    def show_main_interface(self, user_info):
        """Mostrar interfaz principal según rol"""
        role = user_info['rol']

        # Configurar ventana principal
        self.root.title(f"{config.APP_NAME} - {user_info['nombre']} ({role})")

        # Crear barra de menú
        self.create_menu_bar(user_info)

        # Crear barra de estado
        self.create_status_bar(user_info)

        # Mostrar módulo según rol
        if role == 'admin':
            self.show_admin_interface()
        elif role == 'recepcionista':
            self.show_reception_interface()

    def create_menu_bar(self, user_info):
        """Crear barra de menú"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Menú Archivo
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=file_menu)
        file_menu.add_command(label="Salir", command=self.on_closing)


        # Menú Ayuda
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=help_menu)
        help_menu.add_command(label="Acerca de", command=self.show_about)

    def create_status_bar(self, user_info):
        """Crear barra de estado"""
        status_frame = ttk.Frame(self.root, relief=tk.SUNKEN, padding=(5, 2))
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)

        # Información de usuario
        ttk.Label(
            status_frame,
            text=f"Usuario: {user_info['nombre']} | Rol: {user_info['rol']}",
            font=('Arial', 9)
        ).pack(side=tk.LEFT)

        # Estado de conexión
        self.status_label = ttk.Label(
            status_frame,
            text="Conectado",
            foreground="green",
            font=('Arial', 9)
        )
        self.status_label.pack(side=tk.RIGHT)

    def show_admin_interface(self):
        """Mostrar interfaz de administrador"""
        from modules.admin_module import AdminModule
        self.admin_module = AdminModule(self.root)

    def show_reception_interface(self):
        """Mostrar interfaz de recepción"""
        from modules.reception_module import ReceptionModule
        self.reception_module = ReceptionModule(self.root)

    def show_about(self):
        """Mostrar información acerca del sistema"""
        about_text = f"""
        {config.APP_NAME} v{config.APP_VERSION}

        Sistema de Gestión Hotelera
        Desarrollado para: {config.COMPANY_NAME}

        © 2025 Hotel Santa Fé

        Base de datos: {config.DB_NAME}
        Usuario MySQL: {config.DB_USER}
        """
        messagebox.showinfo("Acerca de", about_text)

    def on_closing(self):
        """Manejar cierre de la aplicación"""
        if messagebox.askokcancel("Salir", "¿Desea salir del sistema?"):
            try:
                db.close()
                self.root.destroy()
            except Exception as e:
                logger.error(f"Error al cerrar: {e}")
                self.root.destroy()

    def run(self):
        """Ejecutar la aplicación"""
        self.root.mainloop()


def main():
    """Función principal"""
    try:
        app = HotelManagementSystem()
        app.run()
    except Exception as e:
        logger.error(f"Error en la aplicación: {e}")
        messagebox.showerror("Error", f"Error crítico: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()