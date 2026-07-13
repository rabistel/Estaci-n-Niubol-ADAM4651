# Estación Meteorológica Niubol NBL-W-61MUWS

Sistema de monitoreo en tiempo real e histórico para la estación meteorológica portátil **Niubol NBL-W-61MUWS**, conectada mediante RS-485 (Modbus RTU) a través del conversor **ADAM-4561** y visualizada a través de un dashboard web local.

---

## Descripción General

La estación meteorológica mide los siguientes **6 parámetros**:
- 🌬️ Velocidad del viento (m/s)
- 🧭 Dirección del viento (°)
- 🌡️ Temperatura del aire (°C)
- 💧 Humedad relativa (%)
- ⏱️ Presión atmosférica (hPa)
- 🌧️ Precipitación (mm)

---

## Arquitectura

```
Estación NBL-W-61MUWS
        │ RS-485 Modbus RTU
ADAM-4561 USB Converter (COM13)
        │ Puerto Serie Virtual
FastAPI Server (server.py)
        │                  │
   SQLite DB          API REST
(weather_data.db)  /api/current
                   /api/history
        │
Dashboard Web (http://localhost:8000)
  ├── index.html
  ├── style.css
  └── app.js (Chart.js)
```

---

## Instalación

### Requisitos
- Python 3.10+
- Conversor USB a RS-485 ADAM-4561 (u otro compatible)
- Driver del ADAM-4561 instalado

### Dependencias
```bash
pip install minimalmodbus pyserial fastapi uvicorn
```

### Configuración
1. Identifica el puerto COM asignado al ADAM-4561 (Administrador de dispositivos en Windows).
2. Edita la variable `PORT` en `server.py`:
   ```python
   PORT = 'COM13'  # Cambia según tu sistema
   ```

### Ejecución
```bash
python server.py
```
Luego abre tu navegador en: **http://localhost:8000**

---

## Estructura del Proyecto

```
Niubol/
├── server.py          # Servidor FastAPI + bucle de lectura Modbus
├── database.py        # Módulo SQLite (inicialización, inserción, consultas)
├── read_sensor.py     # Script standalone de lectura del sensor (consola)
├── static/
│   ├── index.html     # Interfaz del dashboard
│   ├── style.css      # Estilos (tema claro, glassmorphism)
│   └── app.js         # Lógica de UI y gráficos (Chart.js)
└── .gitignore
```

---

## Parámetros de Comunicación Modbus RTU

| Parámetro     | Valor       |
|---------------|-------------|
| Protocolo     | Modbus RTU  |
| Interfaz      | RS-485      |
| Baud Rate     | 9600 bps    |
| Bits de datos | 8           |
| Paridad       | Ninguna     |
| Bits de parada| 1           |
| Dirección     | 1 (default) |

### Registros (Holding Registers, FC=03)

| Registro | Parámetro       | Factor     |
|----------|-----------------|------------|
| 0        | Velocidad viento| ÷ 100 m/s  |
| 1        | Dirección viento| directo °  |
| 2        | Temperatura     | ÷ 10 °C    |
| 3        | Humedad         | ÷ 10 %     |
| 4        | Presión         | ÷ 10 hPa   |
| 5        | Precipitación   | ÷ 10 mm    |

> **Nota:** El valor `32767` en el registro de precipitación indica sensor no disponible o no inicializado.

---

## Dashboard Web

- Frecuencia de lectura del sensor: **cada 3 minutos**
- Filtros rápidos del gráfico histórico: **8h / 12h / 24h / 48h / 72h / 1 semana**
- Gráficos: Temperatura (°C) y Humedad relativa (%)
- Diseño: Tema claro premium con glassmorphism

---

## Licencia

MIT License
