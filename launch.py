from __future__ import annotations

import os
import shutil
import signal
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path


def puerto_libre() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def esperar_servidor(host: str, port: int, timeout: float = 20.0) -> bool:
    inicio = time.time()
    while time.time() - inicio < timeout:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.3)
    return False


def abrir_en_nueva_ventana(url: str) -> bool:
    navegadores = [
        ("msedge", ["--new-window"], []),
        (
            "msedge",
            ["--new-window"],
            [
                r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            ],
        ),
        ("chrome", ["--new-window"], []),
        (
            "chrome",
            ["--new-window"],
            [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            ],
        ),
        ("firefox", ["-new-window"], []),
        (
            "firefox",
            ["-new-window"],
            [r"C:\Program Files\Mozilla Firefox\firefox.exe"],
        ),
    ]
    for exe, flags, rutas_fijas in navegadores:
        ruta = shutil.which(exe)
        if not ruta:
            for candidata in rutas_fijas:
                if os.path.exists(candidata):
                    ruta = candidata
                    break
        if ruta:
            subprocess.Popen(
                [ruta, *flags, url],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return True
    try:
        if os.name == "nt":
            os.startfile(url)
        else:
            webbrowser.open(url, new=1)
        return True
    except OSError:
        return False


def main() -> None:
    host = "127.0.0.1"
    port = puerto_libre()
    raiz = Path(__file__).resolve().parent

    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "app.py",
        "--server.address",
        host,
        "--server.port",
        str(port),
        "--server.headless",
        "true",
        "--browser.gatherUsageStats",
        "false",
    ]

    proceso = subprocess.Popen(cmd, cwd=raiz, env=os.environ.copy())
    try:
        if not esperar_servidor(host, port):
            raise RuntimeError("No fue posible iniciar Streamlit dentro del tiempo esperado.")

        base = f"http://{host}:{port}"
        url_ascensor = f"{base}?view=ascensor"
        url_droga = f"{base}?view=droga"
        ok_1 = abrir_en_nueva_ventana(url_ascensor)
        time.sleep(0.8)
        ok_2 = abrir_en_nueva_ventana(url_droga)
        if not (ok_1 and ok_2):
            webbrowser.open_new_tab(url_ascensor)
            webbrowser.open_new_tab(url_droga)

        print("Aplicacion iniciada.")
        print(f"Ascensor: {url_ascensor}")
        print(f"Droga:    {url_droga}")
        print("Presiona Ctrl+C para detener.")

        while proceso.poll() is None:
            time.sleep(0.5)

    except KeyboardInterrupt:
        pass
    finally:
        if proceso.poll() is None:
            proceso.send_signal(signal.SIGINT)
            try:
                proceso.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proceso.kill()


if __name__ == "__main__":
    main()
