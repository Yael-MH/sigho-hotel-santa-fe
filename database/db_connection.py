import mysql.connector
from mysql.connector import Error
import config
import logging

logger = logging.getLogger(__name__)


class DatabaseConnection:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        """Establecer conexión con la base de datos"""
        try:
            self.connection = mysql.connector.connect(
                host=config.DB_HOST,
                user=config.DB_USER,
                password=config.DB_PASSWORD,
                database=config.DB_NAME,
                port=config.DB_PORT,
                charset='utf8mb4',
                collation='utf8mb4_unicode_ci'
            )

            if self.connection.is_connected():
                logger.info(f"Conexión exitosa a la base de datos: {config.DB_NAME}")
                return True

        except Error as e:
            logger.error(f"Error al conectar a MySQL: {e}")
            return False

    def get_connection(self):
        """Obtener la conexión activa"""
        if self.connection is None or not self.connection.is_connected():
            self.connect()
        return self.connection

    def execute_query(self, query, params=None, fetch=True):
        """Ejecutar una consulta SQL"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params or ())

            if fetch and query.strip().upper().startswith('SELECT'):
                result = cursor.fetchall()
            else:
                self.connection.commit()
                result = cursor.lastrowid

            cursor.close()
            return result

        except Error as e:
            logger.error(f"Error en la consulta: {e}")
            self.connection.rollback()
            raise

    def test_connection(self):
        """Probar la conexión a la base de datos"""
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT 1")
            cursor.close()
            return True
        except Error:
            return False

    def close(self):
        """Cerrar la conexión"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Conexión cerrada")

# Instancia global de la conexión
db = DatabaseConnection()