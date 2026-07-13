import minimalmodbus
import serial
import time

PORT = 'COM13' 
SLAVE_ADDRESS = 1

# Inicializar el instrumento Modbus RTU
instrument = minimalmodbus.Instrument(PORT, SLAVE_ADDRESS)
instrument.serial.baudrate = 9600
instrument.serial.bytesize = 8
instrument.serial.parity = serial.PARITY_NONE
instrument.serial.stopbits = 1
instrument.serial.timeout = 1.0  # Tiempo entre dos comunicaciones: 1 segundo
instrument.mode = minimalmodbus.MODE_RTU
instrument.clear_buffers_before_each_transaction = True

print(f"Conectando a la estación meteorológica Niubol en {PORT} (Dirección Modbus: {SLAVE_ADDRESS})...")
print("Presiona Ctrl+C para salir.\n")

while True:
    try:
        data = instrument.read_registers(registeraddress=0, number_of_registers=6, functioncode=3)
        
        
        wind_speed = data[0] / 100.0       # Velocidad del viento (m/s)
        wind_direction = data[1]           # Dirección del viento (grados, 0-360°)
        
        # Temperatura
        raw_temp = data[2]
        temp = (raw_temp - 65536) / 10.0 if raw_temp > 32767 else raw_temp / 10.0
        
        humidity = data[3] / 10.0          # Humedad relativa (% HR)
        pressure = data[4] / 10.0          # Presión atmosférica (hPa)
        
        # Precipitación acumulada / Lluvia
        raw_rainfall = data[5]
        if raw_rainfall == 32767:
            rainfall_str = "No disponible (32767)"
        else:
            rainfall_str = f"{raw_rainfall / 10.0:.1f} mm"
        
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Datos recibidos:")
        print(f"  - Velocidad del Viento: {wind_speed:.2f} m/s")
        print(f"  - Dirección del Viento: {wind_direction}°")
        print(f"  - Temperatura Aire:     {temp:.1f} °C")
        print(f"  - Humedad Relativa:     {humidity:.1f} %")
        print(f"  - Presión Atmosférica:  {pressure:.1f} hPa")
        print(f"  - Precipitación / Lluvia: {rainfall_str}")
        print("-" * 45)
        
    except Exception as e:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Error al leer datos del sensor: {e}")
        print("-" * 45)
        
    time.sleep(30.0)
