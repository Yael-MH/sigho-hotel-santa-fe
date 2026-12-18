
from pathlib import Path

# Configuración de la base de datos
DB_HOST = 'localhost'
DB_USER = 'admin_hotel'
DB_PASSWORD = 'Amenazzy'  # Contraseña
DB_NAME = 'hotel_santa_fe'
DB_PORT = 3306

# Configuración de la aplicación
APP_NAME = 'Sistema de Gestión Hotelera'
APP_VERSION = '1.0'
COMPANY_NAME = 'Hotel Santa Fé'
COMPANY_RFC = 'HOT123456XYZ'

# Rutas de archivos
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'database'
REPORTS_DIR = BASE_DIR / 'reports'
BACKUP_DIR = BASE_DIR / 'backups'

# Crear directorios si no existen
for directory in [DATA_DIR, REPORTS_DIR, BACKUP_DIR]:
    directory.mkdir(exist_ok=True)

# Configuración de facturación CFDI
CFDI_VERSION = '4.0'
PAC_URL = 'https://pruebas.pac.com.mx'  # URL del PAC para pruebas

# Configuración de interfaz
# Configuración de interfaz (estilo hotel elegante)
THEME_COLORS = {
    'primary': '#1B3A4B',     # Azul profundo (confianza y calma)
    'secondary': '#D4AF37',   # Dorado suave (elegancia)
    'success': '#3A7D44',     # Verde sobrio (confirmaciones)
    'danger': '#B23A48',      # Rojo vino (errores, advertencias)
    'warning': '#E09F3E',     # Ámbar suave
    'info': '#4A6FA5',        # Azul intermedio
    'light': '#F5F3EF',       # Beige claro (fondos)
    'dark': '#2A2A2A'         # Gris oscuro elegante
}


# Configuración de sesión
SESSION_TIMEOUT = 1800  # 30 minutos en segundos
MAX_LOGIN_ATTEMPTS = 5

# Configuración de backup
BACKUP_SCHEDULE = 'daily'  # daily, weekly, monthly
BACKUP_RETENTION_DAYS = 30