from __future__ import annotations

import numpy as np
import pandas as pd


def simular_nivel_droga(
    n_corridas: int,
    horas: int = 24 * 7,
    mu: float = 0.0055,
    sigma: float = 0.0015,
    c0: float = 1.0,
    seed: int | None = None,
) -> dict[str, pd.DataFrame | np.ndarray]:
    if n_corridas <= 0:
        raise ValueError("El numero de corridas debe ser mayor que 0.")
    if horas <= 0:
        raise ValueError("El horizonte de horas debe ser mayor que 0.")
    if c0 <= 0:
        raise ValueError("La concentracion inicial debe ser mayor que 0.")
    if sigma < 0:
        raise ValueError("La desviacion estandar no puede ser negativa.")

    rng = np.random.default_rng(seed)
    niveles = np.empty((n_corridas, horas + 1), dtype=float)
    niveles[:, 0] = c0

    for t in range(horas):
        tasa = rng.normal(loc=mu, scale=sigma, size=n_corridas)
        tasa = np.clip(tasa, 0.0, 1.0)
        niveles[:, t + 1] = niveles[:, t] * (1 - tasa)

    horas_idx = np.arange(horas + 1)
    resumen_tiempo = pd.DataFrame(
        {
            "hora": horas_idx,
            "media": niveles.mean(axis=0),
            "p5": np.percentile(niveles, 5, axis=0),
            "p50": np.percentile(niveles, 50, axis=0),
            "p95": np.percentile(niveles, 95, axis=0),
        }
    )
    finales = pd.DataFrame(
        {
            "corrida": np.arange(1, n_corridas + 1),
            "nivel_final": niveles[:, -1],
        }
    )

    return {"resumen_tiempo": resumen_tiempo, "finales": finales, "niveles": niveles}


def resumen_droga(finales: pd.DataFrame, umbral: float = 0.30) -> dict[str, float]:
    nivel = finales["nivel_final"]
    return {
        "media_final": float(nivel.mean()),
        "mediana_final": float(nivel.median()),
        "p5_final": float(nivel.quantile(0.05)),
        "p95_final": float(nivel.quantile(0.95)),
        "prob_bajo_umbral": float((nivel < umbral).mean()),
    }
