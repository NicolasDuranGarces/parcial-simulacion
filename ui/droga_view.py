from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from simulacion.droga import resumen_droga, simular_nivel_droga


def _explicar_grafica(linea_1: str, linea_2: str, linea_3: str) -> None:
    st.caption(f"{linea_1}\n{linea_2}\n{linea_3}")


def _tiempo_a_umbral(niveles: np.ndarray, umbral: float) -> tuple[np.ndarray, float]:
    debajo = niveles < umbral
    existe = debajo.any(axis=1)
    primer_idx = np.argmax(debajo, axis=1).astype(float)
    primer_idx[~existe] = np.nan
    prob_nunca = float((~existe).mean())
    return primer_idx, prob_nunca


def render_droga_view() -> None:
    st.title("Ejercicio 2: Simulacion del Nivel de Droga")
    st.markdown(
        "### Pregunta del ejercicio\n"
        "Como cambia el nivel de droga en el tiempo cuando la eliminacion por hora es aleatoria "
        "con distribucion normal (media 0.55%, desviacion 0.15%)?"
    )
    st.info(
        "Modelo: simulacion numerica estocastica con Monte Carlo y dosis unica."
    )

    with st.sidebar:
        st.subheader("Parametros Droga")
        n_corridas = st.number_input(
            "Numero de corridas", min_value=100, max_value=50_000, value=10_000, step=100
        )
        dias = st.number_input(
            "Horizonte (dias)", min_value=1, max_value=30, value=7, step=1
        )
        mu_pct = st.number_input(
            "Media eliminacion (% por hora)",
            min_value=0.01,
            max_value=5.0,
            value=0.55,
            step=0.01,
        )
        sigma_pct = st.number_input(
            "Desv. estandar (% por hora)",
            min_value=0.0,
            max_value=2.0,
            value=0.15,
            step=0.01,
        )
        nivel_inicial = st.number_input(
            "Nivel inicial (%)",
            min_value=1.0,
            max_value=200.0,
            value=100.0,
            step=1.0,
        )
        umbral = st.number_input(
            "Umbral clinico (%)",
            min_value=1.0,
            max_value=100.0,
            value=30.0,
            step=1.0,
        )
        seed = st.number_input("Semilla (opcional)", min_value=0, value=123, step=1)

    if int(n_corridas) > 20_000:
        st.warning("Con muchas corridas la simulacion puede tardar un poco mas.")

    horas = int(dias) * 24
    umbral_frac = float(umbral) / 100.0
    resultado = simular_nivel_droga(
        n_corridas=int(n_corridas),
        horas=horas,
        mu=float(mu_pct) / 100.0,
        sigma=float(sigma_pct) / 100.0,
        c0=float(nivel_inicial) / 100.0,
        seed=int(seed),
    )
    resumen_tiempo = resultado["resumen_tiempo"].copy()
    finales_frac = resultado["finales"].copy()
    niveles = resultado["niveles"]

    r = resumen_droga(finales_frac, umbral=umbral_frac)
    media_final = float(finales_frac["nivel_final"].mean())
    std_final = float(finales_frac["nivel_final"].std(ddof=1))
    se_final = std_final / np.sqrt(len(finales_frac))
    ic95_inf = media_final - 1.96 * se_final
    ic95_sup = media_final + 1.96 * se_final

    prob_bajo_umbral_hora = (niveles < umbral_frac).mean(axis=0)
    t_umbral, prob_nunca = _tiempo_a_umbral(niveles, umbral=umbral_frac)
    t_umbral_validos = t_umbral[~np.isnan(t_umbral)]
    mediana_t_umbral = float(np.median(t_umbral_validos)) if len(t_umbral_validos) else np.nan
    auc_promedio = float(np.mean(np.trapezoid(niveles, dx=1.0, axis=1)))

    resumen_tiempo[["media", "p5", "p50", "p95"]] *= 100
    finales = finales_frac.copy()
    finales["nivel_final"] *= 100

    st.subheader("Respuesta corta del modelo")
    st.success(
        f"Al final de {int(dias)} dia(s), el nivel medio esperado es {r['media_final']*100:.2f}% "
        f"(IC95% [{ic95_inf*100:.2f}%, {ic95_sup*100:.2f}%])."
    )
    st.markdown(
        f"- Probabilidad de terminar por debajo de {umbral:.0f}%: {r['prob_bajo_umbral']*100:.2f}%.\n"
        f"- Tiempo mediano para bajar de {umbral:.0f}%: "
        f"{'no ocurre en el horizonte' if np.isnan(mediana_t_umbral) else f'{mediana_t_umbral:.0f} horas'}.\n"
        f"- Probabilidad de no bajar nunca de {umbral:.0f}% en el horizonte: {prob_nunca*100:.2f}%.\n"
        f"- Exposicion promedio (AUC en fraccion-hora): {auc_promedio:.2f}."
    )

    st.subheader("Indicadores clave")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Media final (%)", f"{r['media_final'] * 100:.2f}")
    c2.metric("Mediana final (%)", f"{r['mediana_final'] * 100:.2f}")
    c3.metric("P5 - P95 final (%)", f"{r['p5_final']*100:.2f} - {r['p95_final']*100:.2f}")
    c4.metric("Prob. bajo umbral", f"{r['prob_bajo_umbral'] * 100:.2f}%")

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=resumen_tiempo["hora"],
            y=resumen_tiempo["p95"],
            mode="lines",
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=resumen_tiempo["hora"],
            y=resumen_tiempo["p5"],
            mode="lines",
            fill="tonexty",
            line=dict(width=0),
            name="Banda p5-p95",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=resumen_tiempo["hora"],
            y=resumen_tiempo["media"],
            mode="lines",
            name="Media",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=resumen_tiempo["hora"],
            y=resumen_tiempo["p50"],
            mode="lines",
            name="Mediana",
        )
    )
    fig.update_layout(
        title="Evolucion del nivel de droga (%)",
        xaxis_title="Hora",
        yaxis_title="Nivel (%)",
    )
    st.plotly_chart(fig, width="stretch")
    _explicar_grafica(
        "La linea de media muestra el comportamiento esperado del nivel de droga con el paso del tiempo.",
        "La banda p5-p95 refleja incertidumbre entre pacientes por la variabilidad de la eliminacion.",
        "Si la banda cruza pronto el umbral clinico, aumenta el riesgo de quedar subdosificado.",
    )

    horas_idx = np.arange(horas + 1)
    fig_riesgo = px.line(
        x=horas_idx,
        y=prob_bajo_umbral_hora * 100,
        title=f"Probabilidad acumulada de estar bajo {umbral:.0f}% por hora",
        labels={"x": "Hora", "y": "Probabilidad (%)"},
    )
    st.plotly_chart(fig_riesgo, width="stretch")
    _explicar_grafica(
        "Esta curva responde a partir de que hora empieza a ser frecuente quedar bajo el umbral.",
        "Una subida temprana implica que muchos pacientes podrian perder efecto terapeutico rapidamente.",
        "Permite decidir intervalo de seguimiento o necesidad de ajustar esquema de dosificacion.",
    )

    fig_hist = px.histogram(
        finales,
        x="nivel_final",
        nbins=40,
        title=f"Distribucion del nivel final al dia {int(dias)}",
        labels={"nivel_final": "Nivel final (%)"},
    )
    st.plotly_chart(fig_hist, width="stretch")
    _explicar_grafica(
        "Describe como quedan distribuidos los pacientes al final del horizonte de simulacion.",
        "Si hay mucha masa a la izquierda del umbral, crece la fraccion de pacientes potencialmente en riesgo.",
        "La anchura del histograma tambien ayuda a evaluar heterogeneidad interindividual.",
    )

    x_cdf = np.sort(finales["nivel_final"].to_numpy(dtype=float))
    y_cdf = np.arange(1, len(x_cdf) + 1) / len(x_cdf)
    fig_cdf = px.line(
        x=x_cdf,
        y=y_cdf,
        title="Curva acumulada (ECDF) del nivel final",
        labels={"x": "Nivel final (%)", "y": "Probabilidad acumulada"},
    )
    st.plotly_chart(fig_cdf, width="stretch")
    _explicar_grafica(
        "Para cualquier nivel final del eje X, la curva indica que porcentaje de pacientes queda en ese valor o menos.",
        "Facilita leer probabilidades puntuales sin depender de bins, por ejemplo porcentaje por debajo de 30%.",
        "Mientras mas empinada en la zona de interes, menor dispersion existe alrededor de ese rango.",
    )

    muestra = min(80, int(n_corridas))
    rng = np.random.default_rng(int(seed) + 777)
    idx = rng.choice(niveles.shape[0], size=muestra, replace=False)
    tray = pd.DataFrame(niveles[idx, :].T * 100)
    tray["hora"] = np.arange(horas + 1)
    tray_long = tray.melt(id_vars="hora", var_name="corrida", value_name="nivel")
    fig_tray = px.line(
        tray_long,
        x="hora",
        y="nivel",
        color="corrida",
        title=f"Trayectorias de muestra ({muestra} corridas)",
        labels={"hora": "Hora", "nivel": "Nivel (%)"},
    )
    fig_tray.update_traces(line=dict(width=1), opacity=0.30)
    fig_tray.update_layout(showlegend=False)
    st.plotly_chart(fig_tray, width="stretch")
    _explicar_grafica(
        "Cada linea representa un paciente simulado y evidencia la variabilidad de trayectorias reales.",
        "Aunque todas decrecen por dosis unica, no todas lo hacen a la misma velocidad por componente estocastica.",
        "Sirve para comunicar que la media por si sola no describe completamente el comportamiento individual.",
    )

    st.subheader("Interpretacion y decision")
    st.markdown(
        "- **Estocastica:** la tasa de eliminacion cambia cada hora segun una normal.\n"
        "- **Deterministica:** dado k, la actualizacion sigue C(t+1)=C(t)(1-k).\n"
        "- **Para decidir:** use la probabilidad bajo umbral y el tiempo a umbral para definir seguimiento o ajuste de dosis."
    )
