# Sistema de Gestión Hotelera Santa Fé

Sistema de escritorio para la gestión integral de operaciones hoteleras.

## Características Principales

-  Gestión de huéspedes y reservas
-  Check-in/Check-out automatizado
-  Control de habitaciones en tiempo real
-  Facturación CFDI 4.0
-  Gestión de inventario
-  Reportes y analytics
-  Múltiples roles de usuario
-  Interface intuitiva con Tkinter

## Requisitos del Sistema

### Software
- Python 3.13 o superior
- MySQL 8.0.42
- PyCharm (recomendado) o cualquier IDE Python

### Hardware Mínimo
- Procesador: Intel i3 8th gen o equivalente
- RAM: 8 GB
- Almacenamiento: 256 GB SSD
- Resolución: 1366x768

## Instalación

### 1. Configurar Base de Datos

```bash
# Conectar a MySQL
mysql -u root -p

# Ejecutar script de creación
mysql> source database/hotel_santa_fe.sql