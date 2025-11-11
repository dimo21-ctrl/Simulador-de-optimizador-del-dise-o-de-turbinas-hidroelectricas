#!/usr/bin/env python3
r"""turbine_simulator_gui.py

Simulador interactivo de turbina hidráulica con interfaz gráfica (Tkinter).
Ajusta Q (caudal) y H (altura) con sliders en tiempo real.
Muestra superficie de eficiencia y parámetros óptimos actualizados en vivo.

Uso (PowerShell):
  .\.venv\Scripts\python.exe .\turbine_simulator_gui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import numpy as np
from scipy.optimize import differential_evolution
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading
from datetime import datetime

# Constantes
rho = 1000.0   # kg/m^3
g = 9.81       # m/s^2


def efficiency_model(R: float, beta_deg: float, Q: float, H: float) -> float:
    """Modelo heurístico de eficiencia.
    
    Entradas:
      R: radio útil de la turbina (m)
      beta_deg: ángulo medio de las palas (grados)
      Q: caudal (m^3/s)
      H: altura neta (m)
    Retorna eficiencia (0..1) estimada.
    """
    beta = np.deg2rad(beta_deg)
    A = np.pi * R ** 2
    V_flow = Q / (A + 1e-12)

    TSR_opt = 1.2 + 2.0 * np.sin(beta)
    U_opt = TSR_opt * V_flow

    Vtheta = U_opt * np.cos(beta)
    P_extracted = rho * Q * U_opt * Vtheta

    P_available = rho * g * Q * H

    baseline_losses = 0.06
    size_penalty = 0.08 * ((0.5 / (R + 1e-6)) ** 0.5)
    angle_penalty = 0.12 * (np.abs(beta_deg - 30) / 30.0)
    losses = baseline_losses + size_penalty + angle_penalty
    losses = np.clip(losses, 0.01, 0.4)

    eta = (P_extracted / (P_available + 1e-12)) * (1.0 - losses)
    eta = np.clip(eta, 0.0, 0.98)
    return float(eta)


def objective(x, Q, H):
    R, beta = x
    if R <= 0.05 or R > 10 or beta <= 5 or beta >= 75:
        return 1.0
    return -efficiency_model(R, beta, Q, H)


def optimize_turbine(Q: float, H: float, R_bounds=(0.2, 3.0), beta_bounds=(10, 60)) -> dict:
    """Optimizar parámetros de turbina."""
    bounds = [R_bounds, beta_bounds]
    result = differential_evolution(objective, bounds, args=(Q, H), seed=42, tol=1e-6, maxiter=100)
    R_opt, beta_opt = result.x
    eta_opt = efficiency_model(R_opt, beta_opt, Q, H)
    return {
        "R": R_opt,
        "beta_deg": beta_opt,
        "eta": eta_opt,
        "success": result.success,
        "message": result.message
    }


def make_surface(Q: float, H: float, R_range: tuple, beta_range: tuple, nR=50, nB=50):
    """Generar superficie de eficiencia."""
    Rs = np.linspace(R_range[0], R_range[1], nR)
    betas = np.linspace(beta_range[0], beta_range[1], nB)
    E = np.zeros((len(Rs), len(betas)))
    for i, R in enumerate(Rs):
        for j, b in enumerate(betas):
            E[i, j] = efficiency_model(R, b, Q, H)
    return Rs, betas, E


class TurbineSimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador Interactivo de Turbina Hidráulica")
        self.root.geometry("1600x900")
        
        # Variables de control (entrada principal)
        self.Q = tk.DoubleVar(value=2.5)
        self.H = tk.DoubleVar(value=12.0)
        
        # Rangos personalizables
        self.R_min = tk.DoubleVar(value=0.2)
        self.R_max = tk.DoubleVar(value=3.0)
        self.beta_min = tk.DoubleVar(value=10.0)
        self.beta_max = tk.DoubleVar(value=60.0)
        
        # Parámetros óptimos actuales
        self.R_opt = tk.DoubleVar(value=0.0)
        self.beta_opt = tk.DoubleVar(value=0.0)
        self.eta_opt = tk.DoubleVar(value=0.0)
        
        # Flag para detener recálculos
        self.is_updating = False
        self.last_update_thread = None
        
        # Historial de gráficos
        self.graph_history = []
        self.current_tab_index = 0
        
        # Crear interfaz
        self.create_widgets()
        
        # Realizar cálculo inicial
        self.update_results()
    
    def create_widgets(self):
        """Crear componentes de la interfaz."""
        # Frame principal izquierdo (controles)
        left_frame = ttk.Frame(self.root, width=300)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=10, pady=10)
        
        # Título
        title_label = ttk.Label(left_frame, text="Parámetros de Entrada", 
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=10)
        
        # Slider Q (Caudal)
        ttk.Label(left_frame, text="Caudal Q (m³/s)").pack(anchor=tk.W, pady=(10, 0))
        self.Q_slider = ttk.Scale(left_frame, from_=0.5, to=5.0, orient=tk.HORIZONTAL, 
                                  variable=self.Q, command=self.on_slider_change)
        self.Q_slider.pack(fill=tk.X, pady=5)
        
        self.Q_label = ttk.Label(left_frame, text="2.50 m³/s", 
                                font=("Arial", 11, "bold"))
        self.Q_label.pack(anchor=tk.CENTER, pady=5)
        
        # Slider H (Altura)
        ttk.Label(left_frame, text="Altura neta H (m)").pack(anchor=tk.W, pady=(15, 0))
        self.H_slider = ttk.Scale(left_frame, from_=5.0, to=25.0, orient=tk.HORIZONTAL, 
                                  variable=self.H, command=self.on_slider_change)
        self.H_slider.pack(fill=tk.X, pady=5)
        
        self.H_label = ttk.Label(left_frame, text="12.00 m", 
                                font=("Arial", 11, "bold"))
        self.H_label.pack(anchor=tk.CENTER, pady=5)
        
        # Separador
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=20)
        
        # Resultados óptimos
        ttk.Label(left_frame, text="Parámetros Óptimos", 
                 font=("Arial", 12, "bold")).pack(anchor=tk.W, pady=(10, 0))
        
        result_frame = ttk.Frame(left_frame)
        result_frame.pack(fill=tk.BOTH, pady=10)
        
        ttk.Label(result_frame, text="Radio R (m):").pack(anchor=tk.W)
        self.R_result = ttk.Label(result_frame, text="0.000", 
                                 font=("Arial", 11, "bold"), foreground="blue")
        self.R_result.pack(anchor=tk.W, pady=(0, 5))
        
        ttk.Label(result_frame, text="Ángulo β (°):").pack(anchor=tk.W)
        self.beta_result = ttk.Label(result_frame, text="0.00", 
                                    font=("Arial", 11, "bold"), foreground="blue")
        self.beta_result.pack(anchor=tk.W, pady=(0, 5))
        
        ttk.Label(result_frame, text="Eficiencia η (%):").pack(anchor=tk.W)
        self.eta_result = ttk.Label(result_frame, text="0.00", 
                                   font=("Arial", 11, "bold"), foreground="green")
        self.eta_result.pack(anchor=tk.W, pady=(0, 5))
        
        # Botones de control
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(button_frame, text="Recalcular", 
                  command=self.update_results).pack(fill=tk.X, pady=5)
        
        ttk.Button(button_frame, text="Reiniciar", 
                  command=self.reset_simulator).pack(fill=tk.X, pady=5)
        
        # Separador
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # Información de historial
        ttk.Label(left_frame, text=f"Gráficos en historial: 0", 
                 font=("Arial", 10)).pack(anchor=tk.W, pady=(10, 0))
        self.history_label = ttk.Label(left_frame, text="(nuevos se agregan al reiniciar)", 
                                      font=("Arial", 9, "italic"), foreground="gray")
        self.history_label.pack(anchor=tk.W)
        
        # Separador
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # Rangos personalizables
        ttk.Label(left_frame, text="Rangos de Optimización", 
                 font=("Arial", 12, "bold")).pack(anchor=tk.W, pady=(10, 0))
        
        ranges_frame = ttk.LabelFrame(left_frame, text="Radio R (m)", padding=5)
        ranges_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(ranges_frame, text="Mín:").pack(side=tk.LEFT, padx=5)
        ttk.Entry(ranges_frame, textvariable=self.R_min, width=8).pack(side=tk.LEFT, padx=5)
        ttk.Label(ranges_frame, text="Máx:").pack(side=tk.LEFT, padx=5)
        ttk.Entry(ranges_frame, textvariable=self.R_max, width=8).pack(side=tk.LEFT, padx=5)
        
        ranges_frame2 = ttk.LabelFrame(left_frame, text="Ángulo β (°)", padding=5)
        ranges_frame2.pack(fill=tk.X, pady=5)
        
        ttk.Label(ranges_frame2, text="Mín:").pack(side=tk.LEFT, padx=5)
        ttk.Entry(ranges_frame2, textvariable=self.beta_min, width=8).pack(side=tk.LEFT, padx=5)
        ttk.Label(ranges_frame2, text="Máx:").pack(side=tk.LEFT, padx=5)
        ttk.Entry(ranges_frame2, textvariable=self.beta_max, width=8).pack(side=tk.LEFT, padx=5)
        
        # Separador
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # Botón guardar PNG
        ttk.Button(left_frame, text="💾 Guardar Gráfico como PNG", 
                  command=self.save_current_graph_as_png).pack(fill=tk.X, pady=10)
        
        # Frame derecho con Notebook (pestañas)
        right_frame = ttk.Frame(self.root)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(right_frame, text="Superficie de Eficiencia", 
                 font=("Arial", 12, "bold")).pack(anchor=tk.W, pady=(0, 5))
        
        # Notebook para pestañas
        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Crear primera pestaña
        self.create_new_tab()
    
    def update_labels(self):
        """Actualizar etiquetas con valores actuales."""
        Q_val = self.Q.get()
        H_val = self.H.get()
        
        self.Q_label.config(text=f"{Q_val:.2f} m³/s")
        self.H_label.config(text=f"{H_val:.2f} m")
        
        self.R_result.config(text=f"{self.R_opt.get():.3f}")
        self.beta_result.config(text=f"{self.beta_opt.get():.2f}")
        self.eta_result.config(text=f"{self.eta_opt.get()*100:.2f}")
    
    def create_new_tab(self):
        """Crear una nueva pestaña con figura y canvas."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        tab_name = f"Gráfico {len(self.graph_history) + 1}"
        
        canvas_frame = ttk.Frame(self.notebook)
        self.notebook.add(canvas_frame, text=tab_name)
        
        fig = Figure(figsize=(7, 6), dpi=100)
        ax = fig.add_subplot(111)
        
        canvas = FigureCanvasTkAgg(fig, master=canvas_frame)
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Guardar en historial
        graph_data = {
            "tab_frame": canvas_frame,
            "fig": fig,
            "ax": ax,
            "canvas": canvas,
            "timestamp": timestamp,
            "Q": self.Q.get(),
            "H": self.H.get(),
            "R_opt": self.R_opt.get(),
            "beta_opt": self.beta_opt.get(),
            "eta_opt": self.eta_opt.get()
        }
        self.graph_history.append(graph_data)
        
        # Seleccionar la nueva pestaña
        self.notebook.select(len(self.graph_history) - 1)
        self.current_tab_index = len(self.graph_history) - 1
        
        # Actualizar etiqueta de historial
        self.history_label.config(
            text=f"({len(self.graph_history)} gráficos guardados)"
        )
        
        return graph_data
    
    def reset_simulator(self):
        """Reiniciar el simulador: limpiar valores y crear nueva pestaña."""
        # Resetear sliders a valores por defecto
        self.Q.set(2.5)
        self.H.set(12.0)
        
        # Crear nueva pestaña
        self.create_new_tab()
        
        # Recalcular con nuevos valores
        self.update_results()
        
        messagebox.showinfo("Reinicio", "Simulador reiniciado. Nueva pestaña creada.")
    
    def save_current_graph_as_png(self):
        """Guardar el gráfico actual como PNG."""
        if not self.graph_history:
            messagebox.showwarning("Advertencia", "No hay gráfico para guardar.")
            return
        
        # Obtener gráfico actual
        current_graph = self.graph_history[self.current_tab_index]
        fig = current_graph["fig"]
        
        # Diálogo para elegir ubicación
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            initialfile=f"turbina_Q{current_graph['Q']:.2f}_H{current_graph['H']:.2f}.png"
        )
        
        if file_path:
            try:
                fig.savefig(file_path, dpi=150, bbox_inches='tight')
                messagebox.showinfo("Éxito", f"Gráfico guardado en:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar: {str(e)}")
    
    
    
    def on_slider_change(self, value=None):
        """Callback cuando se mueven los sliders."""
        self.update_labels()
        # Lanzar actualización en thread para no bloquear UI
        if self.last_update_thread and self.last_update_thread.is_alive():
            # Esperar a que termine si hay una actualización en curso
            self.last_update_thread.join(timeout=0.1)
        
        self.last_update_thread = threading.Thread(target=self.update_results, daemon=True)
        self.last_update_thread.start()
    
    def update_results(self):
        """Calcular y mostrar resultados optimizados."""
        if self.is_updating:
            return
        
        self.is_updating = True
        try:
            Q = self.Q.get()
            H = self.H.get()
            
            # Obtener rangos personalizables
            try:
                R_min = self.R_min.get()
                R_max = self.R_max.get()
                beta_min = self.beta_min.get()
                beta_max = self.beta_max.get()
            except tk.TclError:
                messagebox.showerror("Error", "Rangos inválidos. Usa números.")
                self.is_updating = False
                return
            
            # Validar entrada
            if Q <= 0 or H <= 0:
                messagebox.showerror("Error", "Q y H deben ser positivos")
                self.is_updating = False
                return
            
            if R_min >= R_max or beta_min >= beta_max:
                messagebox.showerror("Error", "Rangos inválidos (mín < máx)")
                self.is_updating = False
                return
            
            # Optimizar
            res = optimize_turbine(Q, H, R_bounds=(R_min, R_max), beta_bounds=(beta_min, beta_max))
            
            self.R_opt.set(res["R"])
            self.beta_opt.set(res["beta_deg"])
            self.eta_opt.set(res["eta"])
            
            # Generar y mostrar gráfico
            Rs, betas, E = make_surface(Q, H, (R_min, R_max), (beta_min, beta_max), nR=50, nB=50)
            
            # Obtener la pestaña actual
            current_graph = self.graph_history[self.current_tab_index]
            ax = current_graph["ax"]
            fig = current_graph["fig"]
            canvas = current_graph["canvas"]
            
            # Limpiar figura COMPLETAMENTE sin dejar residuos
            fig.clear()
            ax = fig.add_subplot(111)
            current_graph["ax"] = ax
            
            # Dibujar contourf
            cs = ax.contourf(betas, Rs, E, levels=20, cmap="viridis")
            
            # Marcar punto óptimo
            ax.scatter(res['beta_deg'], res['R'], color='red', s=100, 
                      marker='*', label='Óptimo', zorder=5, edgecolors='white', linewidth=2)
            
            ax.set_xlabel("Ángulo pala β (°)", fontsize=10)
            ax.set_ylabel("Radio R (m)", fontsize=10)
            ax.set_title(f"Eficiencia (Q={Q:.2f} m³/s, H={H:.2f} m)\nRangos: R=[{R_min:.2f}, {R_max:.2f}], β=[{beta_min:.0f}, {beta_max:.0f}]°", 
                        fontsize=10)
            ax.legend(loc='upper left')
            
            # Colorbar
            cbar = fig.colorbar(cs, ax=ax, label="Eficiencia η")
            
            fig.tight_layout()
            canvas.draw()
            
            # Actualizar labels
            self.update_labels()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error en cálculo: {str(e)}")
        finally:
            self.is_updating = False


def main():
    root = tk.Tk()
    app = TurbineSimulatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
