from pathlib import Path

import cv2
import numpy as np

CARPETA_ENTRADA = Path(__file__).resolve().parent / "entrada"
RUTA_SALIDA = Path(__file__).resolve().parent / "salidas" / "firma.png"
EXTENSIONES_IMAGEN = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def buscar_imagen_entrada() -> Path:
    if not CARPETA_ENTRADA.is_dir():
        raise FileNotFoundError(
            f"Crea la carpeta de entrada y coloca allí la fotografía de la firma: {CARPETA_ENTRADA}"
        )
    imagenes = sorted(
        ruta
        for ruta in CARPETA_ENTRADA.iterdir()
        if ruta.is_file() and ruta.suffix.lower() in EXTENSIONES_IMAGEN
    )
    if not imagenes:
        raise FileNotFoundError(
            f"No hay ninguna imagen en la carpeta de entrada: {CARPETA_ENTRADA}"
        )
    if len(imagenes) > 1:
        nombres = ", ".join(ruta.name for ruta in imagenes)
        raise ValueError(
            f"Hay más de una imagen en {CARPETA_ENTRADA}; "
            f"deja solo la fotografía a procesar: {nombres}"
        )
    return imagenes[0]


def main() -> None:
    ruta_entrada = buscar_imagen_entrada()

    imagen = cv2.imdecode(np.fromfile(ruta_entrada, dtype=np.uint8), cv2.IMREAD_COLOR)
    if imagen is None:
        raise ValueError(f"No se pudo decodificar la imagen: {ruta_entrada}")

    gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)

    # 2) Otsu binario: firma (oscura) = 0, fondo (claro) = 255
    _, binaria = cv2.threshold(gris, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # 3) Negación: fondo = 0, firma = 1
    invertida = cv2.bitwise_not(binaria)
    mascara = (invertida > 0).astype(np.uint8)

    # 4) PNG BGRA: BGR = 0 (negro) en todo el lienzo, alfa opaco solo en el trazo
    rgba = np.zeros((*mascara.shape, 4), dtype=np.uint8)
    rgba[:, :, 3] = mascara * 255

    RUTA_SALIDA.parent.mkdir(parents=True, exist_ok=True)
    ok, buffer = cv2.imencode(".png", rgba)
    if not ok:
        raise RuntimeError(f"No se pudo codificar el PNG: {RUTA_SALIDA}")
    buffer.tofile(str(RUTA_SALIDA))
    print(f"Fotografía procesada: {ruta_entrada}")
    print(f"PNG guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
