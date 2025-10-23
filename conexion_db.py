# Conexión a Base de Datos - Sistema de Ventas de Pizzas
import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

class ConexionDB:
    """Clase para manejar la conexión y operaciones con la base de datos SQLite"""
    
    def __init__(self, nombre_db: str = "ventas_pizzas.db"):
        """
        Inicializa la conexión a la base de datos
    
        """
        self.nombre_db = nombre_db
        self.ruta_db = os.path.join(os.path.dirname(__file__), nombre_db)
        self.conexion = None
        self.cursor = None
        
    def conectar(self) -> bool:
        """
        Establece la conexión con la base de datos
        """
        try:
            self.conexion = sqlite3.connect(self.ruta_db)
            self.cursor = self.conexion.cursor()
            
            # Habilitar foreign keys
            self.cursor.execute("PRAGMA foreign_keys = ON")
            
            # Crear las tablas si no existen
            self.crear_tablas()
            
            return True
        except sqlite3.Error as e:
            print(f"Error al conectar con la base de datos: {e}")
            return False
    
    def desconectar(self):
        """Cierra la conexión con la base de datos"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.conexion:
                self.conexion.close()
        except sqlite3.Error as e:
            print(f"Error al desconectar: {e}")
    
    def crear_tablas(self):
        """Crea las tablas necesarias para el sistema"""
        try:
            # Tabla de pizzas
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS pizzas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE,
                    descripcion TEXT,
                    precio REAL NOT NULL CHECK(precio > 0),
                    ingredientes TEXT,
                    categoria TEXT DEFAULT 'Tradicional',
                    disponible BOOLEAN DEFAULT 1,
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabla de clientes
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS clientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    telefono TEXT,
                    email TEXT,
                    direccion TEXT,
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabla de ventas
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS ventas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cliente_id INTEGER,
                    fecha_venta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    total REAL NOT NULL CHECK(total >= 0),
                    metodo_pago TEXT DEFAULT 'Efectivo',
                    estado TEXT DEFAULT 'Completada',
                    observaciones TEXT,
                    FOREIGN KEY (cliente_id) REFERENCES clientes (id)
                )
            """)
            
            # Tabla de detalles de venta
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS detalle_ventas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    venta_id INTEGER NOT NULL,
                    pizza_id INTEGER NOT NULL,
                    cantidad INTEGER NOT NULL CHECK(cantidad > 0),
                    precio_unitario REAL NOT NULL CHECK(precio_unitario > 0),
                    subtotal REAL NOT NULL CHECK(subtotal > 0),
                    FOREIGN KEY (venta_id) REFERENCES ventas (id) ON DELETE CASCADE,
                    FOREIGN KEY (pizza_id) REFERENCES pizzas (id)
                )
            """)
            
            # Tabla de configuración del sistema
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS configuracion (
                    clave TEXT PRIMARY KEY,
                    valor TEXT NOT NULL,
                    descripcion TEXT,
                    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Insertar datos iniciales
            self.insertar_datos_iniciales()
            
            self.conexion.commit()
            print("Tablas creadas exitosamente")
            
        except sqlite3.Error as e:
            print(f"Error al crear las tablas: {e}")
            self.conexion.rollback()
    
    def insertar_datos_iniciales(self):
        """Inserta datos iniciales en la base de datos"""
        try:
            # Verificar si ya existen pizzas
            self.cursor.execute("SELECT COUNT(*) FROM pizzas")
            if self.cursor.fetchone()[0] == 0:
                pizzas_iniciales = [
                    ("Margherita", "Pizza clásica con tomate, mozzarella y albahaca", 12.50, "Tomate, Mozzarella, Albahaca", "Tradicional"),
                    ("Pepperoni", "Pizza con pepperoni y queso mozzarella", 15.00, "Tomate, Mozzarella, Pepperoni", "Tradicional"),
                    ("Hawaiana", "Pizza con jamón y piña", 16.50, "Tomate, Mozzarella, Jamón, Piña", "Especial"),
                    ("Cuatro Quesos", "Pizza con cuatro tipos de queso", 18.00, "Mozzarella, Gorgonzola, Parmesano, Ricotta", "Especial"),
                    ("Vegetariana", "Pizza con vegetales frescos", 14.00, "Tomate, Mozzarella, Pimientos, Champiñones, Cebolla", "Vegetariana")
                ]
                
                self.cursor.executemany("""
                    INSERT INTO pizzas (nombre, descripcion, precio, ingredientes, categoria)
                    VALUES (?, ?, ?, ?, ?)
                """, pizzas_iniciales)
            
            # Insertar configuración inicial
            configuraciones = [
                ("nombre_empresa", "Pizzería El Buen Sabor", "Nombre de la empresa"),
                ("telefono_empresa", "555-0123", "Teléfono de contacto"),
                ("direccion_empresa", "Av. Principal 123", "Dirección de la empresa"),
                ("impuesto_venta", "0.16", "Porcentaje de impuesto sobre ventas"),
                ("moneda", "USD", "Moneda utilizada")
            ]
            
            for clave, valor, descripcion in configuraciones:
                self.cursor.execute("""
                    INSERT OR IGNORE INTO configuracion (clave, valor, descripcion)
                    VALUES (?, ?, ?)
                """, (clave, valor, descripcion))
                
        except sqlite3.Error as e:
            print(f"Error al insertar datos iniciales: {e}")
    
    def ejecutar_consulta(self, consulta: str, parametros: tuple = ()) -> List[Dict[str, Any]]:
        """
        Ejecuta una consulta SELECT y retorna los resultados
        
        Args:
            consulta (str): Consulta SQL
            parametros (tuple): Parámetros para la consulta
            
        Returns:
            List[Dict[str, Any]]: Lista de diccionarios con los resultados
        """
        try:
            self.cursor.execute(consulta, parametros)
            columnas = [descripcion[0] for descripcion in self.cursor.description]
            resultados = []
            
            for fila in self.cursor.fetchall():
                resultado = dict(zip(columnas, fila))
                resultados.append(resultado)
            
            return resultados
        except sqlite3.Error as e:
            print(f"Error al ejecutar consulta: {e}")
            return []
    
    def ejecutar_comando(self, comando: str, parametros: tuple = ()) -> bool:
        """
        Ejecuta un comando SQL (INSERT, UPDATE, DELETE)
        
        Args:
            comando (str): Comando SQL
            parametros (tuple): Parámetros para el comando
            
        Returns:
            bool: True si el comando fue exitoso, False en caso contrario
        """
        try:
            self.cursor.execute(comando, parametros)
            self.conexion.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error al ejecutar comando: {e}")
            self.conexion.rollback()
            return False
    
    def obtener_ultimo_id(self) -> Optional[int]:
        """
        Obtiene el ID del último registro insertado
        
        Returns:
            Optional[int]: ID del último registro o None si hay error
        """
        try:
            return self.cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Error al obtener último ID: {e}")
            return None
    
    def contar_registros(self, tabla: str, condicion: str = "", parametros: tuple = ()) -> int:
        """
        Cuenta los registros en una tabla
        
        Args:
            tabla (str): Nombre de la tabla
            condicion (str): Condición WHERE (opcional)
            parametros (tuple): Parámetros para la condición
            
        Returns:
            int: Número de registros
        """
        try:
            consulta = f"SELECT COUNT(*) FROM {tabla}"
            if condicion:
                consulta += f" WHERE {condicion}"
            
            self.cursor.execute(consulta, parametros)
            return self.cursor.fetchone()[0]
        except sqlite3.Error as e:
            print(f"Error al contar registros: {e}")
            return 0
    
    def backup_database(self, archivo_backup: str) -> bool:
        """
        Crea una copia de seguridad de la base de datos
        
        Args:
            archivo_backup (str): Nombre del archivo de backup
            
        Returns:
            bool: True si el backup fue exitoso, False en caso contrario
        """
        try:
            # Crear conexión para el backup
            backup_conexion = sqlite3.connect(archivo_backup)
            
            # Hacer backup
            self.conexion.backup(backup_conexion)
            
            backup_conexion.close()
            return True
        except sqlite3.Error as e:
            print(f"Error al crear backup: {e}")
            return False

# Funciones de utilidad para el sistema
def obtener_conexion() -> ConexionDB:
    """
    Obtiene una instancia de conexión a la base de datos
    
    Returns:
        ConexionDB: Instancia de conexión
    """
    db = ConexionDB()
    if db.conectar():
        return db
    else:
        raise Exception("No se pudo conectar a la base de datos")

def ejecutar_transaccion(funciones: List[tuple]) -> bool:
    """
    Ejecuta múltiples comandos en una transacción
    
    Args:
        funciones (List[tuple]): Lista de tuplas (comando, parametros)
        
    Returns:
        bool: True si todas las operaciones fueron exitosas, False en caso contrario
    """
    db = obtener_conexion()
    try:
        for comando, parametros in funciones:
            if not db.ejecutar_comando(comando, parametros):
                return False
        return True
    except Exception as e:
        print(f"Error en transacción: {e}")
        return False
    finally:
        db.desconectar()

# Pruebas de la conexión
if __name__ == "__main__":
    print("Probando conexión a la base de datos...")
    
    db = ConexionDB()
    if db.conectar():
        print("✅ Conexión exitosa")
        
        # Probar consulta
        pizzas = db.ejecutar_consulta("SELECT * FROM pizzas LIMIT 3")
        print(f"📊 Pizzas encontradas: {len(pizzas)}")
        
        for pizza in pizzas:
            print(f"  - {pizza['nombre']}: ${pizza['precio']}")
        
        db.desconectar()
        print("✅ Conexión cerrada")
    else:
        print("❌ Error en la conexión")
