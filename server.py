import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import database
import minimalmodbus
import serial
import os

# Puerto y dirección Modbus (Ajustar según tu sistema)
PORT = 'COM13'
SLAVE_ADDRESS = 1

# Estado global de la última lectura en memoria
latest_reading = None
instrument = None

def get_instrument():
    global instrument
    if instrument is None:
        try:
            instrument = minimalmodbus.Instrument(PORT, SLAVE_ADDRESS)
            instrument.serial.baudrate = 9600
            instrument.serial.bytesize = 8
            instrument.serial.parity = serial.PARITY_NONE
            instrument.serial.stopbits = 1
            instrument.serial.timeout = 1.0
            instrument.mode = minimalmodbus.MODE_RTU
            instrument.clear_buffers_before_each_transaction = True
            print(f"Puerto Modbus inicializado con éxito en {PORT}")
        except Exception as e:
            print(f"Error al inicializar Modbus en el puerto {PORT}: {e}")
            instrument = None
    return instrument

async def read_sensor_loop():
    """Bucle asíncrono para leer el sensor cada 5 segundos e insertar en BD."""
    global latest_reading
    print("Iniciando tarea de lectura en segundo plano...")
    
    while True:
        try:
            inst = get_instrument()
            if inst is None:
                raise ConnectionError("El puerto serie o el sensor no están disponibles.")
            
            # Ejecutar la llamada bloqueante de lectura Modbus en un executor
            loop = asyncio.get_event_loop()
            data = await loop.run_in_executor(
                None,
                lambda: inst.read_registers(registeraddress=0, number_of_registers=6, functioncode=3)
            )
            
            # Escalar datos según la resolución del sensor NBL-W-61MUWS
            wind_speed = data[0] / 100.0
            wind_direction = data[1]
            
            raw_temp = data[2]
            temperature = (raw_temp - 65536) / 10.0 if raw_temp > 32767 else raw_temp / 10.0
            
            humidity = data[3] / 10.0
            pressure = data[4] / 10.0
            
            # "No disponible"
            raw_rainfall = data[5]
            if raw_rainfall == 32767:
                rainfall_str = "No disp."
            else:
                rainfall_str = f"{raw_rainfall / 10.0:.1f} mm"
            
            # Guardar registro en la base de datos
            database.save_reading(
                wind_speed=wind_speed,
                wind_direction=wind_direction,
                temperature=temperature,
                humidity=humidity,
                pressure=pressure,
                rainfall=rainfall_str
            )
            
            # Actualizar última lectura en caché
            latest_reading = database.get_latest_reading()
            
        except Exception as e:
            print(f"Error de lectura del sensor: {e}")
            # Mantiene el último dato pero no actualiza si falla
            # La UI detectará si el dato es viejo por el timestamp
            pass
            
        # Consultar cada 3 minutos (180 segundos)
        await asyncio.sleep(180.0)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Asegurar inicialización de la base de datos
    database.init_db()
    
    # 2. Iniciar la tarea de lectura del sensor en segundo plano
    task = asyncio.create_task(read_sensor_loop())
    
    yield
    
    # 3. Cancelar la tarea en segundo plano al apagar el servidor
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("Tarea de lectura en segundo plano cancelada con éxito.")

# Crear aplicación FastAPI con soporte lifespan
app = FastAPI(
    title="Estación Meteorológica Niubol",
    description="API y Servidor para leer la estación NBL-W-61MUWS",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/api/current")
def get_current_reading():
    """Retorna la lectura más reciente de la estación meteorológica."""
    global latest_reading
    if latest_reading is None:
        latest_reading = database.get_latest_reading()
    return latest_reading

@app.get("/api/history")
def get_historical_readings(limit: int = 100):
    """Retorna un arreglo de lecturas históricas ordenadas cronológicamente."""
    return database.get_historical_readings(limit)

# Servir el frontend estático
static_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
app.mount("/", StaticFiles(directory=static_path, html=True), name="static")

if __name__ == '__main__':
    import uvicorn
    # Inicializar servidor web local en puerto 8000
    print("Iniciando servidor Uvicorn en http://localhost:8000")
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
