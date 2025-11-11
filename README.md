# 🌊 Simulador Interactivo de Turbina Hidráulica

## Descripción General

Sistema de **optimización y simulación de turbinas hidráulicas** con interfaz gráfica interactiva (Tkinter). Permite ajustar parámetros de flujo (Q) y altura (H) en tiempo real, visualizar superficies de eficiencia y exportar resultados.

### Características Principales

✨ **Interfaz Gráfica Interactiva** — Sliders para Q y H, actualización en vivo  
📊 **Visualización de Eficiencia** — Gráficos contour con punto óptimo marcado  
🎛️ **Rangos Personalizables** — Define manualmente rangos de R y β  
💾 **Exportación de Imágenes** — Guarda gráficos como PNG  
📈 **Historial de Escenarios** — Pestañas para comparar múltiples casos  
⚡ **Cálculo en Tiempo Real** — Threading para UI responsiva  

---

## 🚀 Instalación Rápida

### Requisitos Previos
- **Python 3.10+** (descarga desde https://www.python.org/downloads/)
  - **IMPORTANTE**: Marca "Add Python to PATH" durante instalación
- **Windows PowerShell** (viene instalado)

### Pasos de Instalación

**1. Descargar o clonar el proyecto:**
```powershell
git clone https://github.com/dimo21-ctrl/Simulador-de-optimizador-del-dise-o-de-turbinas-hidroelectricas.git
cd "Simulador-de-optimizador-del-dise-o-de-turbinas-hidroelectricas"
```

**2. Crear entorno virtual:**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**3. Instalar dependencias:**
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**4. Ejecutar simulador:**
```powershell
python .\turbine_simulator_gui.py
```

---

## 📋 Estructura del Proyecto

```
├── turbine_simulator_gui.py      # Simulador con GUI (MAIN)
├── optimize_turbine.py           # Script original (CLI)
├── requirements.txt              # Dependencias Python
├── README.md                     # Este archivo
└── INSTALACION_Y_USO.md         # Guía detallada (si disponible)
```

---

## 🎮 Cómo Usar

### Panel Principal

**Lado Izquierdo — Controles:**
- 🎚️ **Caudal Q**: 0.5–5.0 m³/s (slider)
- 📏 **Altura H**: 5–25 m (slider)
- 📊 **Parámetros Óptimos**: R, β, η (actualización en vivo)
- 🎯 **Rangos Personalizables**: Radio R y Ángulo β (campos de entrada)
- 🔄 **Botones**: Recalcular, Reiniciar
- 💾 **Guardar PNG**: Exporta gráfico actual

**Lado Derecho — Gráfico:**
- 🌈 Superficie de eficiencia (mapa de calor)
- ⭐ Punto óptimo marcado en rojo
- 📑 Pestañas para múltiples escenarios

### Flujo Típico

1. **Ajusta parámetros** con sliders
2. **Observa gráfico** actualizarse en tiempo real
3. **Personaliza rangos** si necesitas búsqueda más fina
4. **Haz clic "Guardar PNG"** para exportar
5. **Haz clic "Reiniciar"** para nuevo escenario

---

## 📊 Ejemplo de Uso

```powershell
# Ejecutar simulador
python .\turbine_simulator_gui.py

# En la GUI:
# 1. Desliza Q a 3.0 m³/s
# 2. Desliza H a 15.0 m
# 3. Cambia Radio R: [0.5, 2.5]
# 4. Cambia Ángulo β: [15, 50]
# 5. Haz clic "Recalcular"
# 6. Haz clic "💾 Guardar Gráfico como PNG"
```

---

## 🔧 Script CLI (Sin GUI)

Si prefieres resultados en consola sin interfaz gráfica:

```powershell
# Ejecutar con parámetros personalizados
python .\optimize_turbine.py --Q 2.5 --H 12.0 --save-csv

# Opciones disponibles:
# --Q <valor>    Caudal (m³/s, default=2.5)
# --H <valor>    Altura (m, default=12.0)
# --Rmin <val>   Radio mínimo (default=0.3)
# --Rmax <val>   Radio máximo (default=2.5)
# --Bmin <val>   Ángulo mínimo (default=12)
# --Bmax <val>   Ángulo máximo (default=55)
# --save-csv     Guardar resultados en opt_results.csv
```

**Salida esperada:**
```
Optimización completa:
  Radio óptimo R = 0.327 m
  Ángulo óptimo beta = 24.82°
  Eficiencia estimada eta = 98.00%
Figura guardada: eficiencia_surface.png
```

---

## 📦 Dependencias

| Paquete | Versión | Propósito |
|---------|---------|----------|
| numpy | ≥1.20 | Cálculos numéricos |
| scipy | ≥1.7 | Optimización (differential_evolution) |
| matplotlib | ≥3.3 | Visualización de gráficos |

Todas se instalan automáticamente desde `requirements.txt`.

---

## ⚙️ Modelo Técnico

### Función de Eficiencia
- Basada en modelo heurístico de turbinas hidráulicas
- Considera: área de entrada, TSR (tip speed ratio), ángulo de palas
- Pérdidas: baseline (6%), tamaño, ángulo
- Rango: 0–98% (clipped)

### Optimización
- **Método**: `scipy.optimize.differential_evolution`
- **Objetivo**: Maximizar eficiencia η(R, β)
- **Tolerancia**: 1e-6
- **Iteraciones máximas**: 100

---

## 🛠️ Troubleshooting

| Problema | Solución |
|----------|----------|
| "No se encuentra Python" | Instala desde https://www.python.org/downloads/ y marca "Add to PATH" |
| "No module named 'numpy'" | Ejecuta: `pip install -r requirements.txt` |
| "Permission denied" (venv) | Ejecuta: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| GUI no aparece | Busca en barra de tareas o reabre desde PowerShell |
| Gráfico se cuelga | Espera a cálculo anterior o haz clic "Recalcular" |

---

## 📁 Generación de Archivos

El simulador puede generar:
- **`eficiencia_surface.png`** — Gráfico exportado (desde botón "Guardar PNG")
- **`opt_results.csv`** — Resultados tabulados (CLI con `--save-csv`)

---

## 🎓 Ejemplos Prácticos

### Caso 1: Río Pequeño
```powershell
# Q bajo, H bajo
python .\turbine_simulator_gui.py
# En GUI: Q=1.5, H=8.0, R=[0.1,1.5], β=[10,45]
```

### Caso 2: Río Grande
```
# Q alto, H alto → Mayor eficiencia esperada
# En GUI: Q=4.5, H=20.0, R=[1.0,4.0], β=[20,60]
```

### Caso 3: Búsqueda Fina
```
# Rangos estrechos alrededor del óptimo
# En GUI: Q=2.5, H=12.0, R=[0.25,0.35], β=[24,26]
```

---

## 📝 Notas Importantes

- El cálculo usa **threading** para evitar congelación de UI
- Cambios en sliders disparan recálculos automáticos
- Cada **"Reiniciar"** crea una nueva pestaña sin perder datos anteriores
- Los gráficos se limpian completamente para evitar superposición

---

## 🔗 Enlaces Útiles

- **Código**: https://github.com/dimo21-ctrl/Simulador-de-optimizador-del-dise-o-de-turbinas-hidroelectricas
- **Python**: https://www.python.org/downloads/
- **NumPy**: https://numpy.org/
- **SciPy**: https://scipy.org/
- **Matplotlib**: https://matplotlib.org/

---

## 📄 Licencia

Este proyecto está disponible bajo licencia MIT. Ver LICENSE para más detalles.

---

**Versión:** 1.0  
**Última actualización:** Noviembre 10, 2025  
**Autor:** Desarrollado con Claude Copilot
