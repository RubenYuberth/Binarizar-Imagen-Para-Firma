# binarizar-imagen

[![Python](https://img.shields.io/badge/Python-3.14%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![uv](https://img.shields.io/badge/gestionado%20con-uv-261230?logo=uv&logoColor=white)](https://docs.astral.sh/uv/)

Programa en Python que toma la fotografía de una firma hecha a lápiz sobre papel, la binariza con el método de Otsu y genera un PNG con el trazo en negro y el fondo transparente.

## ¿Qué hace?

1. Toma la fotografía de la firma desde la carpeta `entrada/` del proyecto (ruta fija dentro del script).
2. Convierte la imagen a escala de grises y la binariza con el método de Otsu.
3. Niega la binarización: fondo = 0, firma = 1.
4. Aplica una limpieza morfológica: una **apertura** elimina motas y detalles pequeños, y un **cierre** rellena huecos y bordes irregulares del trazo. Los tamaños se escalan al lado menor de la imagen.
5. Guarda el resultado en `salidas/firma_AAAAMMDD_HHMMSS.png` (con marca de tiempo para no sobreescribir ejecuciones anteriores) como PNG con canal alfa: el trazo de la firma queda negro y el fondo transparente.

## Requisitos

- [uv](https://docs.astral.sh/uv/) como gestor de paquetes y entornos (descarga Python 3.14 automáticamente si no lo tienes instalado).
- Una fotografía de una firma a lápiz en formato `.jpg`, `.jpeg`, `.png`, `.bmp`, `.tif`, `.tiff` o `.webp`.

## Instalación

1. Clona el repositorio (sustituye `TU_USUARIO` por tu usuario de GitHub):

   ```bash
   git clone https://github.com/TU_USUARIO/binarizar-imagen.git
   cd binarizar-imagen
   ```

2. Instala uv si aún no lo tienes:

   **Windows (PowerShell):**

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

   **macOS / Linux:**

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. Instala las dependencias del proyecto:

   ```bash
   uv sync
   ```

   uv crea el entorno virtual `.venv`, instala `opencv-python` y `numpy`, y descarga la versión de Python indicada en `.python-version` (3.14) si hace falta.

## Uso

1. Crea la carpeta `entrada/` si no existe y coloca allí la fotografía de la firma. Debe haber exactamente una imagen:

   ```
   entrada/
   └── mi_firma.jpg
   ```

2. Ejecuta:

   ```bash
   uv run main.py
   ```

3. El resultado queda en `salidas/firma_AAAAMMDD_HHMMSS.png`: sólo el trazo de la firma en negro sobre fondo transparente. Cada ejecución crea un archivo nuevo con su marca de tiempo, así no se sobreescriben resultados anteriores.

## Estructura del proyecto

```
binarizar-imagen/
├── entrada/          # fotografía de entrada (ignorada por git)
├── salidas/          # PNG generado (ignorada por git)
├── main.py           # pipeline de binarización
├── pyproject.toml    # dependencias y configuración del proyecto
├── uv.lock           # versiones exactas de las dependencias
└── .python-version   # versión de Python del proyecto (3.14)
```

## Notas

- La ruta de entrada es fija (`entrada/` dentro del proyecto) y debe contener exactamente una imagen; el script avisa si la carpeta no existe, está vacía o hay varias imágenes.
- La limpieza morfológica se ajusta con las constantes `ESCALA_APERTURA` y `ESCALA_CIERRE` al inicio de `main.py` (fracción del lado menor de la imagen). El script imprime los tamaños de kernel usados en cada ejecución.
- Otsu es un umbral global: en fotografías con iluminación muy desigual pueden aparecer motas en el fondo o trazos discontinuos.
