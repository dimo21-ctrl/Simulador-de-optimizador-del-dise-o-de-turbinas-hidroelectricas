# 📘 Simulador Interactivo de Turbina Hidráulica
## Guía de Instalación y Uso

---

## 📋 Contenido
1. [Requisitos Previos](#requisitos-previos)
2. [Instalación Paso a Paso](#instalación-paso-a-paso)
3. [Cómo Usar el Simulador](#cómo-usar-el-simulador)
4. [Descripción de Componentes](#descripción-de-componentes)
5. [Ejemplos de Uso](#ejemplos-de-uso)
6. [Solución de Problemas](#solución-de-problemas)

---

## 🔧 Requisitos Previos

### Sistema Operativo
- **Windows 10/11** (64-bit)

### Software Requerido
- **Python 3.10 o superior** (descargar desde https://www.python.org/downloads/)
- **PowerShell** (incluido en Windows)

### Archivos Necesarios
Debe tener en la carpeta `C:\Users\IFER-14\Downloads`:
- `turbine_simulator_gui.py` ✓ (ya está)
- `optimize_turbine.py` ✓ (ya está)
- `requirements.txt` ✓ (ya está)

---

## 🚀 Instalación Paso a Paso

### Paso 1: Verificar que Python está instalado

Abre **PowerShell** y ejecuta:

```powershell
python --version
```

**Resultado esperado**: `Python 3.10.x` o superior

Si ves un error, instala Python desde https://www.python.org/downloads/ marcando "Add Python to PATH".

---

### Paso 2: Navegar a la carpeta del proyecto

Copia y pega en PowerShell:

```powershell
Set-Location -Path "C:\Users\IFER-14\Downloads"
```

---

### Paso 3: Crear un entorno virtual (virtualenv)

Ejecuta:

```powershell
python -m venv .venv
```

**¿Qué hace?** Crea una carpeta `.venv` con un entorno Python aislado para este proyecto.

**Tiempo estimado**: 1-2 minutos

---

### Paso 4: Actualizar pip

Ejecuta:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
```

**¿Qué hace?** Actualiza pip (gestor de paquetes de Python) a la última versión.

---

### Paso 5: Instalar dependencias

Ejecuta:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**¿Qué hace?** Instala los paquetes necesarios:
- `numpy` — cálculos numéricos
- `scipy` — optimización (differential_evolution)
- `matplotlib` — gráficos interactivos

**Tiempo estimado**: 3-5 minutos

**Resultado esperado**: Múltiples líneas de instalación finalizando con `Successfully installed...`

---

## ▶️ Cómo Ejecutar el Simulador

### Opción 1: Ejecución Simple

Una vez instalado, en PowerShell (en la carpeta Downloads) ejecuta:

```powershell
.\.venv\Scripts\python.exe .\turbine_simulator_gui.py
```

**Resultado**: Se abrirá una ventana gráfica con el simulador.

---

### Opción 2: Crear un Acceso Directo (Recomendado para uso frecuente)

1. Abre Bloc de Notas
2. Copia y pega lo siguiente:

```batch
@echo off
cd /d C:\Users\IFER-14\Downloads
.\.venv\Scripts\python.exe .\turbine_simulator_gui.py
pause
```

3. Guarda el archivo como `Ejecutar_Simulador.bat` en `C:\Users\IFER-14\Downloads`
4. Haz doble clic en `Ejecutar_Simulador.bat` para correr el simulador

---

## 📊 Cómo Usar el Simulador

### Interfaz Gráfica

La ventana está dividida en **2 secciones**:

#### **Panel Izquierdo (Controles)**
- Sliders y campos de entrada
- Parámetros óptimos
- Botones de acción

#### **Panel Derecho (Gráfico)**
- Superficie de eficiencia (coloreada)
- Punto óptimo marcado con estrella roja (★)
- Pestañas para múltiples escenarios

---

### Parámetros de Entrada

#### 1️⃣ **Caudal Q (m³/s)**
- **Rango**: 0.5 a 5.0 m³/s
- **Cómo cambiar**: Desliza el slider o mueve el mouse sobre él
- **Valor por defecto**: 2.5 m³/s
- **Significado**: Flujo de agua que pasa por la turbina

#### 2️⃣ **Altura neta H (m)**
- **Rango**: 5.0 a 25.0 m
- **Cómo cambiar**: Desliza el slider
- **Valor por defecto**: 12.0 m
- **Significado**: Diferencia de altura entre entrada y salida de agua

---

### Rangos de Optimización (Avanzado)

Personaliza los rangos de búsqueda para la optimización:

#### **Radio R (m)**
- **Mín**: Valor mínimo que puede tomar el radio (p.ej., 0.2)
- **Máx**: Valor máximo que puede tomar el radio (p.ej., 3.0)
- **Unidad**: metros
- **Restricción**: Mín < Máx

#### **Ángulo β (°)**
- **Mín**: Valor mínimo del ángulo de pala (p.ej., 10)
- **Máx**: Valor máximo del ángulo de pala (p.ej., 60)
- **Unidad**: grados
- **Restricción**: Mín < Máx

---

### Parámetros Óptimos (Resultados)

Se actualizan **en tiempo real** mientras cambias Q y H:

- **Radio R (m)**: Radio óptimo de la turbina (azul)
- **Ángulo β (°)**: Ángulo óptimo de las palas (azul)
- **Eficiencia η (%)**: Eficiencia estimada (verde)

---

### Botones de Control

| Botón | Función |
|-------|---------|
| **Recalcular** | Fuerza el cálculo con valores actuales (útil si cambias rangos) |
| **Reiniciar** | Resetea Q=2.5, H=12.0 y crea una nueva pestaña |
| **💾 Guardar Gráfico como PNG** | Exporta la gráfica actual como archivo PNG |

---

## 🎯 Descripción de Componentes

### Gráfico: Superficie de Eficiencia

El gráfico muestra:

- **Eje X**: Ángulo de pala β (°)
- **Eje Y**: Radio R (m)
- **Colores**: Eficiencia estimada (azul=baja, amarillo=alta)
- **Estrella roja (★)**: Punto óptimo encontrado

**Interpretación**:
- Zonas amarillas = mejor eficiencia
- Zonas azules = menor eficiencia
- La estrella indica la combinación R y β que maximiza la eficiencia

---

### Historial de Gráficos (Pestañas)

Cada vez que haces clic en **"Reiniciar"**, se crea una nueva pestaña:

- **Gráfico 1**: Primer escenario
- **Gráfico 2**: Segundo escenario
- **Gráfico 3**: Tercero, etc.

Puedes navegar entre pestañas para comparar resultados sin perder datos.

---

## 💡 Ejemplos de Uso

### Ejemplo 1: Análisis Rápido (5 minutos)

1. **Ejecuta** el simulador
2. **Desliza Q** a 3.0 m³/s
3. **Desliza H** a 15.0 m
4. **Observa** los parámetros óptimos cambian en tiempo real
5. **Resultado**: Ves que con mayor caudal y altura, el radio óptimo cambia

---

### Ejemplo 2: Exploración de Rangos (10 minutos)

1. **Q = 2.5**, **H = 12.0** (valores por defecto)
2. **Cambia Radio R**:
   - Mín: `0.1`
   - Máx: `5.0`
3. **Cambia Ángulo β**:
   - Mín: `5`
   - Máx: `75`
4. **Haz clic "Recalcular"**
5. **Guarda el gráfico**: Botón "💾 Guardar Gráfico como PNG"
6. **Resultado**: Ves la superficie completa con rangos amplios

---

### Ejemplo 3: Comparación de Escenarios (15 minutos)

**Escenario 1: Bajo caudal**
- Q = 1.0 m³/s, H = 10.0 m
- Haz clic "Guardar Gráfico como PNG"
- Nombre: `turbina_Q1.00_H10.00.png`

**Escenario 2: Alto caudal**
- Cambia Q a 4.0 m³/s
- Haz clic "Reiniciar" → nueva pestaña
- Nombre: `turbina_Q4.00_H12.00.png`

**Resultado**: Comparas visualmente cómo cambia la eficiencia con diferentes caudales

---

## 🔍 Solución de Problemas

### ❌ Error: "No se encuentra Python"

**Causa**: Python no está en PATH

**Solución**:
1. Desinstala Python
2. Descarga de https://www.python.org/downloads/
3. **IMPORTANTE**: Marca "Add Python to PATH" durante la instalación
4. Reinicia PowerShell
5. Verifica: `python --version`

---

### ❌ Error: "ModuleNotFoundError: No module named 'numpy'"

**Causa**: Las dependencias no se instalaron correctamente

**Solución**:
```powershell
Set-Location -Path "C:\Users\IFER-14\Downloads"
.\.venv\Scripts\python.exe -m pip install --upgrade numpy scipy matplotlib
```

---

### ❌ Error: "Rangos inválidos (mín < máx)"

**Causa**: El valor mínimo es mayor o igual al máximo

**Solución**: Verifica que:
- R_min < R_max (p.ej., 0.2 < 3.0)
- β_min < β_max (p.ej., 10 < 60)

---

### ❌ La ventana no aparece

**Causa**: Tkinter no está instalado (raro en Windows)

**Solución**:
```powershell
.\.venv\Scripts\python.exe -m pip install tkinter
```

---

### ❌ El gráfico se actualiza lentamente

**Causa**: Es normal en cálculos complejos

**Solución**: Espera 2-3 segundos. Si persiste, reduce los rangos (p.ej., R: [0.2, 2.0] en lugar de [0.1, 5.0])

---

## 📁 Estructura de Archivos

Después de la instalación, tu carpeta debe verse así:

```
C:\Users\IFER-14\Downloads\
│
├── turbine_simulator_gui.py        (main app)
├── optimize_turbine.py             (script base)
├── requirements.txt                (dependencias)
├── INSTALACION_Y_USO.md            (esta guía)
├── README.md                       (readme original)
│
├── .venv\                          (entorno virtual - creado automáticamente)
│   ├── Scripts\
│   │   ├── python.exe
│   │   ├── pip.exe
│   │   └── ...
│   ├── Lib\
│   └── ...
│
├── eficiencia_surface.png          (gráfico guardado)
└── turbina_Q*.png                  (gráficos exportados)
```

---

## ⚡ Atajos Útiles

### Limpiar caché de Python (si hay problemas)
```powershell
Set-Location -Path "C:\Users\IFER-14\Downloads"
Remove-Item -Recurse -Force __pycache__
```

### Verificar paquetes instalados
```powershell
.\.venv\Scripts\python.exe -m pip list
```

### Actualizar todos los paquetes
```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip numpy scipy matplotlib
```

---

## 📞 Ayuda Rápida

| Problema | Comando/Solución |
|----------|------------------|
| Quiero reiniciar todo | `Remove-Item -Recurse -Force .venv` luego repite Paso 3-5 |
| Guardar gráfico en carpeta específica | Usa el diálogo "Guardar como" que aparece al hacer clic en "💾" |
| Cambiar valores por defecto | Edita líneas 118-121 en `turbine_simulator_gui.py` |
| Ver resultados en CSV | Los datos están en las pestañas; cópialos manualmente |

---

## 🎓 Conceptos Principales

### ¿Qué es la Eficiencia?
La eficiencia (η) es el porcentaje de energía hidráulica convertida en energía mecánica útil. Valores típicos: 70-98%.

### ¿Qué son Q y H?
- **Q (Caudal)**: Volumen de agua por segundo (m³/s)
- **H (Altura)**: Energía potencial disponible (metros)

### ¿Qué es R (Radio)?
El radio efectivo de la turbina. Mayor radio = mayor tamaño.

### ¿Qué es β (Ángulo de Pala)?
El ángulo de ataque de las palas. Afecta cómo el agua interactúa con la turbina.

---

## 📚 Referencias

- **NumPy**: https://numpy.org/
- **SciPy**: https://scipy.org/
- **Matplotlib**: https://matplotlib.org/
- **Tkinter**: https://docs.python.org/3/library/tkinter.html

---

## ✅ Checklist de Instalación

- [ ] Python 3.10+ instalado
- [ ] PowerShell abierto en `C:\Users\IFER-14\Downloads`
- [ ] Entorno virtual creado (`.venv`)
- [ ] pip actualizado
- [ ] Dependencias instaladas (`requirements.txt`)
- [ ] Simulador ejecutado correctamente
- [ ] Gráfico visible con punto óptimo marcado

---

**¡Listo para usar!** 🚀

Si tienes problemas, verifica que completaste todos los pasos de instalación en orden.

---

*Última actualización: Noviembre 10, 2025*
