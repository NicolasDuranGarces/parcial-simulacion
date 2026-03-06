from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from simulacion.ascensor import probabilidad_pisos, simular_espera


def _explicar_grafica(linea_1: str, linea_2: str, linea_3: str) -> None:
    st.caption(f"{linea_1}\n{linea_2}\n{linea_3}")


def _metricas_espera(df: pd.DataFrame, umbral_largo: float) -> dict[str, float]:
    x = df["espera_seg"].to_numpy(dtype=float)
    n = len(x)
    media = float(x.mean())
    std = float(x.std(ddof=1)) if n > 1 else 0.0
    se = std / np.sqrt(n) if n > 1 else 0.0
    ic95_inf = media - 1.96 * se
    ic95_sup = media + 1.96 * se
    return {
        "media_seg": media,
        "mediana_seg": float(np.median(x)),
        "std_seg": std,
        "cv_pct": (std / media * 100.0) if media > 0 else 0.0,
        "p90_seg": float(np.percentile(x, 90)),
        "p95_seg": float(np.percentile(x, 95)),
        "ic95_inf_seg": float(ic95_inf),
        "ic95_sup_seg": float(ic95_sup),
        "prob_espera_larga": float((x > umbral_largo).mean()),
    }


def _tabla_resumen(
    data: dict[str, pd.DataFrame], umbral_largo: float
) -> pd.DataFrame:
    filas = []
    for nombre, df in data.items():
        m = _metricas_espera(df, umbral_largo=umbral_largo)
        filas.append(
            {
                "escenario": nombre,
                "media (s)": m["media_seg"],
                "mediana (s)": m["mediana_seg"],
                "desv. est. (s)": m["std_seg"],
                "CV (%)": m["cv_pct"],
                "p90 (s)": m["p90_seg"],
                "p95 (s)": m["p95_seg"],
                "IC95 media inf (s)": m["ic95_inf_seg"],
                "IC95 media sup (s)": m["ic95_sup_seg"],
                f"P(espera > {umbral_largo:.0f}s)": m["prob_espera_larga"],
            }
        )
    return pd.DataFrame(filas).sort_values("escenario")


def _ecdf(serie: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    x = np.sort(serie.to_numpy(dtype=float))
    y = np.arange(1, len(x) + 1) / len(x)
    return x, y


def _sensibilidad_ascensores(
    n_corridas: int,
    segundos_por_piso: float,
    peso_piso_1: float,
    max_ascensores: int,
    umbral_largo: float,
    seed: int,
) -> pd.DataFrame:
    filas = []
    for origen in (1, 15):
        for n_asc in range(1, max_ascensores + 1):
            df = simular_espera(
                origen_pedido=origen,
                n_corridas=n_corridas,
                t_por_piso=segundos_por_piso,
                peso_piso1=peso_piso_1,
                num_ascensores=n_asc,
                seed=seed + origen * 1000 + n_asc,
            )
            m = _metricas_espera(df, umbral_largo=umbral_largo)
            filas.append(
                {
                    "origen": f"Piso {origen}",
                    "num_ascensores": n_asc,
                    "media_seg": m["media_seg"],
                    "p95_seg": m["p95_seg"],
                    "prob_espera_larga": m["prob_espera_larga"],
                }
            )
    return pd.DataFrame(filas)


def render_ascensor_view() -> None:
    st.title("Ejercicio 1: Simulacion de Espera de Ascensor")
    st.markdown(
        "### Pregunta del ejercicio\n"
        "Cuanto tiempo espera una persona cuando pide el ascensor desde el piso 1, "
        "y que cambia al pedirlo desde el piso 15?"
    )
    st.info(
        "Modelo: Monte Carlo estocastico de eventos discretos. "
        "El piso 1 es 3 veces mas probable que cada piso del 2 al 15."
    )

    with st.sidebar:
        st.subheader("Parametros Ascensor")
        n_corridas = st.number_input(
            "Numero de corridas", min_value=100, max_value=500_000, value=10_000, step=100
        )
        segundos_por_piso = st.number_input(
            "Segundos por piso", min_value=1.0, max_value=20.0, value=3.0, step=0.5
        )
        peso_piso_1 = st.number_input(
            "Peso probabilistico piso 1", min_value=1.0, max_value=20.0, value=3.0, step=0.5
        )
        num_ascensores = st.number_input(
            "Numero de ascensores (escenario actual)",
            min_value=1,
            max_value=8,
            value=1,
            step=1,
        )
        max_ascensores_eval = st.number_input(
            "Max ascensores para analisis comparativo",
            min_value=1,
            max_value=12,
            value=max(3, int(num_ascensores)),
            step=1,
        )
        umbral_media = st.number_input(
            "Umbral media para diagnostico (s)",
            min_value=5.0,
            max_value=60.0,
            value=18.0,
            step=1.0,
        )
        umbral_p95 = st.number_input(
            "Umbral P95 para diagnostico (s)",
            min_value=5.0,
            max_value=80.0,
            value=30.0,
            step=1.0,
        )
        umbral_largo = st.number_input(
            "Umbral de espera larga (s)",
            min_value=5.0,
            max_value=80.0,
            value=20.0,
            step=1.0,
        )
        seed = st.number_input("Semilla (opcional)", min_value=0, value=42, step=1)

    df_p1 = simular_espera(
        origen_pedido=1,
        n_corridas=int(n_corridas),
        t_por_piso=float(segundos_por_piso),
        peso_piso1=float(peso_piso_1),
        num_ascensores=int(num_ascensores),
        seed=int(seed),
    )
    df_p15 = simular_espera(
        origen_pedido=15,
        n_corridas=int(n_corridas),
        t_por_piso=float(segundos_por_piso),
        peso_piso1=float(peso_piso_1),
        num_ascensores=int(num_ascensores),
        seed=int(seed) + 1,
    )

    escenarios = {"Pedido en piso 1": df_p1, "Pedido en piso 15": df_p15}
    resumen = _tabla_resumen(escenarios, umbral_largo=float(umbral_largo))

    m1 = _metricas_espera(df_p1, umbral_largo=float(umbral_largo))
    m15 = _metricas_espera(df_p15, umbral_largo=float(umbral_largo))
    diagnostico_1 = (m1["media_seg"] <= umbral_media) and (m1["p95_seg"] <= umbral_p95)
    diagnostico_15 = (m15["media_seg"] <= umbral_media) and (m15["p95_seg"] <= umbral_p95)

    sensibilidad = _sensibilidad_ascensores(
        n_corridas=int(n_corridas),
        segundos_por_piso=float(segundos_por_piso),
        peso_piso_1=float(peso_piso_1),
        max_ascensores=int(max_ascensores_eval),
        umbral_largo=float(umbral_largo),
        seed=int(seed),
    )
    objetivo_p1 = sensibilidad[
        (sensibilidad["origen"] == "Piso 1")
        & (sensibilidad["media_seg"] <= umbral_media)
        & (sensibilidad["p95_seg"] <= umbral_p95)
    ]
    ascensores_recomendados = (
        int(objetivo_p1["num_ascensores"].min()) if not objetivo_p1.empty else None
    )

    st.subheader("Respuesta corta del modelo")
    if ascensores_recomendados is None:
        st.warning(
            "Con los umbrales actuales, ni con el maximo de ascensores evaluado se cumple simultaneamente media y p95 para piso 1."
        )
    else:
        st.success(
            f"Para el piso 1, el minimo para cumplir los umbrales configurados es {ascensores_recomendados} ascensor(es)."
        )

    st.markdown(
        f"- Piso 1 con {int(num_ascensores)} ascensor(es): media {m1['media_seg']:.2f}s, p95 {m1['p95_seg']:.2f}s, P(espera>{umbral_largo:.0f}s)={m1['prob_espera_larga']*100:.1f}%.\n"
        f"- Piso 15 con {int(num_ascensores)} ascensor(es): media {m15['media_seg']:.2f}s, p95 {m15['p95_seg']:.2f}s, P(espera>{umbral_largo:.0f}s)={m15['prob_espera_larga']*100:.1f}%.\n"
        f"- Diagnostico rapido: Piso 1 {'cumple' if diagnostico_1 else 'no cumple'} y Piso 15 {'cumple' if diagnostico_15 else 'no cumple'}."
    )

    st.subheader("Resumen estadistico")
    st.dataframe(resumen, width="stretch")

    probs = probabilidad_pisos(pisos=15, peso_piso1=float(peso_piso_1))
    fig_probs = px.bar(
        probs,
        x="piso",
        y="probabilidad",
        title="Distribucion inicial del ascensor por piso",
    )
    st.plotly_chart(fig_probs, width="stretch")
    _explicar_grafica(
        "La barra del piso 1 debe verse mas alta porque su probabilidad es triple frente a cada piso 2..15.",
        "Si aumentas el peso del piso 1, la espera al pedir desde piso 1 tiende a bajar y desde piso 15 puede subir.",
        "Esta grafica valida que la simulacion respeta el supuesto probabilistico principal del ejercicio.",
    )

    combinado = pd.concat(
        [
            df_p1.assign(escenario="Pedido en piso 1"),
            df_p15.assign(escenario="Pedido en piso 15"),
        ],
        ignore_index=True,
    )
    fig_hist = px.histogram(
        combinado,
        x="espera_seg",
        color="escenario",
        nbins=40,
        barmode="overlay",
        title="Distribucion de tiempos de espera",
        labels={"espera_seg": "Espera (segundos)"},
    )
    fig_hist.update_traces(opacity=0.60)
    st.plotly_chart(fig_hist, width="stretch")
    _explicar_grafica(
        "Muestra como se reparte la espera en ambos escenarios: piso 1 y piso 15.",
        "Si la distribucion de un escenario se desplaza a la derecha, ese escenario implica mas segundos de espera.",
        "Tambien permite ver si hay colas largas de espera que no se aprecian solo con el promedio.",
    )

    x1, y1 = _ecdf(df_p1["espera_seg"])
    x15, y15 = _ecdf(df_p15["espera_seg"])
    fig_cdf = go.Figure()
    fig_cdf.add_trace(go.Scatter(x=x1, y=y1, mode="lines", name="Pedido piso 1"))
    fig_cdf.add_trace(go.Scatter(x=x15, y=y15, mode="lines", name="Pedido piso 15"))
    fig_cdf.update_layout(
        title="Curva acumulada (ECDF) de tiempos de espera",
        xaxis_title="Espera (s)",
        yaxis_title="Probabilidad acumulada",
    )
    st.plotly_chart(fig_cdf, width="stretch")
    _explicar_grafica(
        "Para un tiempo t en el eje X, la curva indica la fraccion de personas que espera como maximo t segundos.",
        "Una curva mas arriba y a la izquierda representa mejor servicio, porque acumula mas rapido bajas esperas.",
        "Es util para responder metas como: que porcentaje espera menos de 15 o 20 segundos.",
    )

    fig_box = px.box(
        combinado,
        x="escenario",
        y="espera_seg",
        title="Comparacion de dispersion por escenario",
        labels={"espera_seg": "Espera (segundos)"},
    )
    st.plotly_chart(fig_box, width="stretch")
    _explicar_grafica(
        "La caja resume mediana y rango intercuartil; los bigotes muestran la extension de valores frecuentes.",
        "Si una caja es mas alta o mas ancha, ese escenario tiene esperas mayores y/o mas variabilidad.",
        "Sirve para comparar estabilidad del servicio entre pedir en piso 1 y pedir en piso 15.",
    )

    fig_sens_media = px.line(
        sensibilidad,
        x="num_ascensores",
        y="media_seg",
        color="origen",
        markers=True,
        title="Sensibilidad: media de espera vs numero de ascensores",
        labels={"num_ascensores": "Numero de ascensores", "media_seg": "Media (s)"},
    )
    fig_sens_media.add_hline(
        y=float(umbral_media),
        line_dash="dash",
        line_color="gray",
        annotation_text="Umbral media",
    )
    st.plotly_chart(fig_sens_media, width="stretch")
    _explicar_grafica(
        "Cada punto muestra como cambia la espera promedio al agregar ascensores.",
        "La linea horizontal marca el umbral objetivo: cuando una curva queda debajo, cumple por media.",
        "Permite estimar el numero minimo de ascensores para mejorar experiencia general.",
    )

    fig_sens_p95 = px.line(
        sensibilidad,
        x="num_ascensores",
        y="p95_seg",
        color="origen",
        markers=True,
        title="Sensibilidad: p95 de espera vs numero de ascensores",
        labels={"num_ascensores": "Numero de ascensores", "p95_seg": "P95 (s)"},
    )
    fig_sens_p95.add_hline(
        y=float(umbral_p95),
        line_dash="dash",
        line_color="gray",
        annotation_text="Umbral p95",
    )
    st.plotly_chart(fig_sens_p95, width="stretch")
    _explicar_grafica(
        "El p95 representa esperas altas: solo 5% de casos queda por encima de ese valor.",
        "Si la curva supera el umbral, todavia existen muchos casos extremos para ese numero de ascensores.",
        "Esta grafica es clave cuando se prioriza calidad percibida y reduccion de esperas muy largas.",
    )

    fig_sens_riesgo = px.line(
        sensibilidad,
        x="num_ascensores",
        y="prob_espera_larga",
        color="origen",
        markers=True,
        title=f"Sensibilidad: riesgo de espera larga (>{umbral_largo:.0f}s)",
        labels={
            "num_ascensores": "Numero de ascensores",
            "prob_espera_larga": "Probabilidad",
        },
    )
    st.plotly_chart(fig_sens_riesgo, width="stretch")
    _explicar_grafica(
        "Indica la probabilidad de superar el umbral de espera larga configurado.",
        "Una pendiente descendente fuerte significa que agregar ascensores reduce claramente el riesgo de inconformidad.",
        "Es una metrica directa para decidir inversiones cuando importa evitar reclamos por demora.",
    )

    st.subheader("Diagnostico y decision final")
    st.markdown(
        "- Si el criterio principal es reducir tiempos extremos, revise primero la curva de **p95**.\n"
        "- Si el objetivo es experiencia promedio, use la curva de **media**.\n"
        "- Si el edificio quiere limitar reclamos por esperas altas, use **P(espera larga)**."
    )
