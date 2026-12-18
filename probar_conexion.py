import mysql.connector
import config

try:
    print(f"Intentando conectar a {config.DB_HOST}:{config.DB_PORT} con el usuario {config.DB_USER}...")
    conexion = mysql.connector.connect(
        host=config.DB_HOST,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME,
        port=config.DB_PORT
    )
    if conexion.is_connected():
        print("¡Conexión exitosa a MySQL!")
        conexion.close()
except Exception as e:
    print(f"\nERROR DETALLADO DE MYSQL: {e}")