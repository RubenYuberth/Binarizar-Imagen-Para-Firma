from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

CARPETA_ENTRADA = Path(__file__).resolve().parent / "entrada"
CARPETA_SALIDA = Path(__file__).resolve().parent / "salidas"
EXTENSIONES_IMAGEN = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
ESCALA_APERTURA = 0.005  # 0.5% del lado menor: elimina motas y detalles pequeños
ESCALA_CIERRE = 0.004  # 0.4% del lado menor: cierra huecos y bordes del trazo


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


def ruta_salida() -> Path:
    sello = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = CARPETA_SALIDA / f"firma_{sello}.png"
    sufijo = 1
    while ruta.exists():
        ruta = CARPETA_SALIDA / f"firma_{sello}_{sufijo}.png"
        sufijo += 1
    return ruta


def _kernel_impar(escala: float, lado_menor: int) -> int:
    k = max(1, round(escala * lado_menor))
    return k if k % 2 == 1 else k + 1


def aplicar_morfologia(mascara: np.ndarray) -> tuple[np.ndarray, int, int]:
    lado_menor = min(mascara.shape)
    k_apertura = _kernel_impar(ESCALA_APERTURA, lado_menor)
    k_cierre = _kernel_impar(ESCALA_CIERRE, lado_menor)
    apertura = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_apertura, k_apertura))
    cierre = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_cierre, k_cierre))
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, apertura)
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_CLOSE, cierre)
    return mascara, k_apertura, k_cierre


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

    # Limpieza morfológica: apertura (detalles pequeños) y cierre (defectos del trazo)
    mascara, k_apertura, k_cierre = aplicar_morfologia(mascara)
    if mascara.sum() == 0:
        raise RuntimeError(
            "La limpieza morfológica eliminó toda la firma; reduce "
            f"ESCALA_APERTURA ({ESCALA_APERTURA}) o ESCALA_CIERRE ({ESCALA_CIERRE})."
        )
    print(f"Limpieza morfológica: apertura {k_apertura}x{k_apertura}, cierre {k_cierre}x{k_cierre}")

    # 4) PNG BGRA: BGR = 0 (negro) en todo el lienzo, alfa opaco solo en el trazo
    rgba = np.zeros((*mascara.shape, 4), dtype=np.uint8)
    rgba[:, :, 3] = mascara * 255

    CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
    ruta = ruta_salida()
    ok, buffer = cv2.imencode(".png", rgba)
    if not ok:
        raise RuntimeError(f"No se pudo codificar el PNG: {ruta}")
    buffer.tofile(str(ruta))
    print(f"Fotografía procesada: {ruta_entrada}")
    print(f"PNG guardado en: {ruta}")


if __name__ == "__main__":
    main()
