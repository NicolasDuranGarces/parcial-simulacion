from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ConfigAscensor:
    pisos: int = 15
    segundos_por_piso: float = 3.0
    peso_piso_1: float = 3.0


def _probabilidades_inicio(config: ConfigAscensor) -> np.ndarray:
    if config.pisos < 2:
        raise ValueError("El numero de pisos debe ser al menos 2.")
    if config.peso_piso_1 <= 0:
        raise ValueError("El peso del piso 1 debe ser positivo.")
    pesos = np.ones(config.pisos, dtype=float)
    pesos[0] = config.peso_piso_1
    return pesos / pesos.sum()


def simular_espera(
    origen_pedido: int,
    n_corridas: int,
    pisos: int = 15,
    t_por_piso: float = 3.0,
    peso_piso1: float = 3.0,
    num_ascensores: int = 1,
    seed: int | None = None,
) -> pd.DataFrame:
    if not 1 <= origen_pedido <= pisos:
        raise ValueError("El piso de origen debe estar entre 1 y el maximo de pisos.")
    if n_corridas <= 0:
        raise ValueError("El numero de corridas debe ser mayor que 0.")
    if num_ascensores <= 0:
        raise ValueError("El numero de ascensores debe ser mayor que 0.")

    config = ConfigAscensor(
        pisos=pisos, segundos_por_piso=t_por_piso, peso_piso_1=peso_piso1
    )
    probabilidades = _probabilidades_inicio(config)
    rng = np.random.default_rng(seed)

    pisos_iniciales = rng.choice(
        np.arange(1, pisos + 1),
        size=(n_corridas, num_ascensores),
        p=probabilidades,
    )
    tiempos = np.abs(pisos_iniciales - origen_pedido) * t_por_piso
    espera = tiempos.min(axis=1)

    return pd.DataFrame(
        {
            "corrida": np.arange(1, n_corridas + 1),
            "origen_pedido": origen_pedido,
            "num_ascensores": num_ascensores,
            "espera_seg": espera,
        }
    )


def resumen_espera(df: pd.DataFrame) -> dict[str, float]:
    espera = df["espera_seg"]
    return {
        "media_seg": float(espera.mean()),
        "mediana_seg": float(espera.median()),
        "p90_seg": float(espera.quantile(0.90)),
        "p95_seg": float(espera.quantile(0.95)),
        "min_seg": float(espera.min()),
        "max_seg": float(espera.max()),
    }


def probabilidad_pisos(pisos: int = 15, peso_piso1: float = 3.0) -> pd.DataFrame:
    config = ConfigAscensor(pisos=pisos, peso_piso_1=peso_piso1)
    probs = _probabilidades_inicio(config)
    return pd.DataFrame(
        {"piso": np.arange(1, pisos + 1), "probabilidad": probs}
    )

