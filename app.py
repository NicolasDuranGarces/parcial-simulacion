from __future__ import annotations

from urllib.parse import urlencode

import streamlit as st
import streamlit.components.v1 as components

from ui.ascensor_view import render_ascensor_view
from ui.droga_view import render_droga_view


def _render_marco_teorico() -> None:
    st.title("Marco Conceptual del Taller")
    st.markdown(
        "### Diferencias clave\n"
        "- **Simulacion numerica:** calcula evolucion de variables con ecuaciones y muestreo.\n"
        "- **Eventos continuos:** el estado cambia continuamente en el tiempo.\n"
        "- **Eventos discretos:** el estado cambia en instantes puntuales (llegadas, solicitudes).\n"
        "- **Deterministico:** mismo resultado con mismos parametros.\n"
        "- **Estocastico:** incluye aleatoriedad; resultados se analizan por distribucion.\n"
    )
    st.info(
        "En este taller ambos ejercicios usan Monte Carlo (estocastico). "
        "Ascensor: eventos discretos por solicitud. Droga: evolucion temporal por pasos horarios."
    )


def _get_base_url() -> str:
    host = st.get_option("server.address") or "localhost"
    port = st.get_option("server.port") or 8501
    return f"http://{host}:{port}"


def _open_both_views(base_url: str) -> None:
    url_asc = f"{base_url}?{urlencode({'view': 'ascensor'})}"
    url_droga = f"{base_url}?{urlencode({'view': 'droga'})}"
    components.html(
        f"""
        <script>
            window.open("{url_asc}", "_blank");
            window.open("{url_droga}", "_blank");
        </script>
        <p>Abriendo vistas del taller...</p>
        """,
        height=40,
    )


def main() -> None:
    st.set_page_config(
        page_title="Taller de Simulacion",
        page_icon=":chart_with_upwards_trend:",
        layout="wide",
    )
    st.sidebar.title("Taller de Simulacion")

    query = st.query_params
    vista_inicial = query.get("view", "ascensor").lower()
    opciones = {
        "ascensor": "Ejercicio 1 - Ascensor",
        "droga": "Ejercicio 2 - Droga",
        "teoria": "Marco Conceptual",
    }
    if vista_inicial not in opciones:
        vista_inicial = "ascensor"

    seleccion = st.sidebar.radio(
        "Navegacion",
        options=list(opciones.keys()),
        index=list(opciones.keys()).index(vista_inicial),
        format_func=lambda x: opciones[x],
    )

    st.sidebar.markdown("---")
    if st.sidebar.button("Abrir ambas vistas en navegador"):
        _open_both_views(_get_base_url())

    if seleccion == "ascensor":
        render_ascensor_view()
    elif seleccion == "droga":
        render_droga_view()
    else:
        _render_marco_teorico()


if __name__ == "__main__":
    main()
