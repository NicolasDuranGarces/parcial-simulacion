# Taller de Simulacion

Aplicacion en Python + Streamlit para resolver:

1. Simulacion de espera de ascensor (piso 1 vs piso 15, con analisis de mas ascensores).
2. Simulacion del nivel de droga (dosis unica, eliminacion Normal \(0.55%, 0.15%\)).

## Requisitos

- Python 3.10+

## Instalacion (recomendada)

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Instalacion con entorno virtual (opcional)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Ejecucion

### Opcion recomendada (abre 2 ventanas/tabs automaticamente)

```powershell
python launch.py
```

Esto abre:
- `...?view=ascensor`
- `...?view=droga`

`launch.py` intenta abrir dos ventanas separadas usando Edge/Chrome/Firefox con `--new-window`.

### Opcion manual con Streamlit

```powershell
streamlit run app.py
```

Luego puedes navegar desde la barra lateral.

## Estructura

- `app.py`: entrada principal Streamlit.
- `launch.py`: inicia Streamlit y abre dos vistas en el navegador.
- `simulacion/ascensor.py`: motor Monte Carlo del ascensor.
- `simulacion/droga.py`: motor Monte Carlo del nivel de droga.
- `ui/ascensor_view.py`: interfaz y graficas del ejercicio 1.
- `ui/droga_view.py`: interfaz y graficas del ejercicio 2.

## Notas de modelado

- **Ascensor**:
  - 15 pisos.
  - Piso 1 tiene probabilidad triple de estado inicial frente a cada piso 2..15.
  - Tiempo por piso configurable (default 3 s).
  - Comparacion entre pedir en piso 1 y pedir en piso 15.
  - What-if: varios ascensores modelados como tiempo minimo entre ascensores independientes.

- **Droga**:
  - Dosis unica.
  - Actualizacion horaria: `C(t+1)=C(t)*(1-k)`.
  - `k ~ Normal(mu, sigma)` truncada a `[0,1]` para mantener valores fisicos.
  - Horizonte por defecto: 7 dias.
# parcial-simulacion
