import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weather_data.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Inicializa la base de datos y crea la tabla si no existe."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weather_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT (datetime('now', 'localtime')),
            wind_speed REAL,
            wind_direction REAL,
            temperature REAL,
            humidity REAL,
            pressure REAL,
            rainfall TEXT
        )
    ''')
    # Crear un índice en timestamp para búsquedas rápidas
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON weather_readings (timestamp)')
    conn.commit()
    conn.close()
    print(f"Base de datos inicializada en: {DB_PATH}")

def save_reading(wind_speed, wind_direction, temperature, humidity, pressure, rainfall):
    """Guarda una lectura del sensor en la base de datos."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO weather_readings (wind_speed, wind_direction, temperature, humidity, pressure, rainfall)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (wind_speed, wind_direction, temperature, humidity, pressure, rainfall))
    conn.commit()
    conn.close()

def get_latest_reading():
    """Recupera la última lectura de la base de datos."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, timestamp, wind_speed, wind_direction, temperature, humidity, pressure, rainfall
        FROM weather_readings
        ORDER BY id DESC
        LIMIT 1
    ''')
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def get_historical_readings(limit=100):
    """Recupera las últimas N lecturas ordenadas cronológicamente."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, timestamp, wind_speed, wind_direction, temperature, humidity, pressure, rainfall
        FROM (
            SELECT * FROM weather_readings
            ORDER BY id DESC
            LIMIT ?
        )
        ORDER BY id ASC
    ''', (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

if __name__ == '__main__':
    # Si se ejecuta este módulo directamente, inicializar la base de datos
    init_db()
