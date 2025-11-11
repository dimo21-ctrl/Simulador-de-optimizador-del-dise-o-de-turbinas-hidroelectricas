#!/usr/bin/env python3
"""optimize_turbine.py

Script que modela y optimiza parámetros de una turbina hidráulica
Parámetros optimizables: radio (R) y ángulo de pala (beta)

Uso (PowerShell):
  python optimize_turbine.py --Q 2.5 --H 12.0

Salida:
  - Imprime parámetros óptimos en consola
  - Guarda figura `eficiencia_surface.png`
  - Guarda resultados en `opt_results.csv` si se solicita
"""
from __future__ import annotations
import argparse
import csv
import os
import numpy as np
from scipy.optimize import differential_evolution
import matplotlib
import matplotlib.pyplot as plt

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
    # área de entrada aproximada
    A = np.pi * R ** 2
    V_flow = Q / (A + 1e-12)  # m/s

    # óptimo tip speed ratio (TSR) aproximado dependiente del ángulo
    TSR_opt = 1.2 + 2.0 * np.sin(beta)
    U_opt = TSR_opt * V_flow

    # Aproximación de la componente tangencial aprovechable
    Vtheta = U_opt * np.cos(beta)
    P_extracted = rho * Q * U_opt * Vtheta

    # Potencia hidráulica disponible
    P_available = rho * g * Q * H

    # Pérdidas heurísticas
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
    # penalizar fuera de dominio plausible
    if R <= 0.05 or R > 10 or beta <= 5 or beta >= 75:
        return 1.0
    return -efficiency_model(R, beta, Q, H)


def optimize_turbine(Q: float, H: float, R_bounds=(0.2, 3.0), beta_bounds=(10, 60)) -> dict:
    bounds = [R_bounds, beta_bounds]
    result = differential_evolution(objective, bounds, args=(Q, H), seed=42, tol=1e-6)
    R_opt, beta_opt = result.x
    eta_opt = efficiency_model(R_opt, beta_opt, Q, H)
    return {"R": R_opt, "beta_deg": beta_opt, "eta": eta_opt, "success": result.success, "message": result.message}


def make_surface(Q: float, H: float, R_range: tuple, beta_range: tuple, nR=80, nB=80):
    Rs = np.linspace(R_range[0], R_range[1], nR)
    betas = np.linspace(beta_range[0], beta_range[1], nB)
    E = np.zeros((len(Rs), len(betas)))
    for i, R in enumerate(Rs):
        for j, b in enumerate(betas):
            E[i, j] = efficiency_model(R, b, Q, H)
    return Rs, betas, E


def save_results_csv(path: str, res: dict, Q: float, H: float):
    header = ["Q", "H", "R_opt_m", "beta_deg_opt", "eta"]
    write_header = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(header)
        writer.writerow([Q, H, res["R"], res["beta_deg"], res["eta"]])


def main(argv=None):
    parser = argparse.ArgumentParser(description="Optimización simplificada de turbina hidráulica")
    parser.add_argument("--Q", type=float, default=2.5, help="Caudal (m^3/s)")
    parser.add_argument("--H", type=float, default=12.0, help="Altura neta (m)")
    parser.add_argument("--Rmin", type=float, default=0.3)
    parser.add_argument("--Rmax", type=float, default=2.5)
    parser.add_argument("--Bmin", type=float, default=12)
    parser.add_argument("--Bmax", type=float, default=55)
    parser.add_argument("--save-csv", action="store_true", help="Guardar resultados en opt_results.csv")
    parser.add_argument("--out-fig", type=str, default="eficiencia_surface.png", help="Archivo figura salida")
    args = parser.parse_args(argv)

    Q = args.Q
    H = args.H

    # Optimización
    res = optimize_turbine(Q, H, R_bounds=(args.Rmin, args.Rmax), beta_bounds=(args.Bmin, args.Bmax))
    print("Optimización completa:")
    print(f"  Radio óptimo R = {res['R']:.3f} m")
    print(f"  Ángulo óptimo beta = {res['beta_deg']:.2f}°")
    print(f"  Eficiencia estimada eta = {res['eta']*100:.2f}%")

    if args.save_csv:
        save_results_csv("opt_results.csv", res, Q, H)
        print("Resultados guardados en opt_results.csv")

    # Generar superficie y figura
    Rs, betas, E = make_surface(Q, H, (args.Rmin, args.Rmax), (args.Bmin, args.Bmax), nR=80, nB=80)

    # Guardar figura sin depender de backend interactivo
    matplotlib.use("Agg")
    fig, ax = plt.subplots(figsize=(8, 5))
    cs = ax.contourf(betas, Rs, E, levels=20, cmap="viridis")
    fig.colorbar(cs, ax=ax, label="Eficiencia estimada")
    ax.scatter(res['beta_deg'], res['R'], color='red', label='Óptimo')
    ax.set_xlabel("Ángulo pala (deg)")
    ax.set_ylabel("Radio R (m)")
    ax.set_title(f"Eficiencia estimada (Q={Q} m^3/s, H={H} m)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(args.out_fig, dpi=150)
    print(f"Figura guardada: {args.out_fig}")


if __name__ == "__main__":
    main()
