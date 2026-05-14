import numpy as np
from PIL import Image


def clamp_8bits(valor):
    valor_inteiro = int(round(valor))

    if valor_inteiro < 0:
        return 0

    if valor_inteiro > 255:
        return 255

    return valor_inteiro


def imagem_para_matriz(imagem_pil, preservar_cores=True):
    if preservar_cores and imagem_pil.mode != "L":
        return np.array(imagem_pil.convert("RGB"), dtype=np.float32), "RGB"

    return np.array(imagem_pil.convert("L"), dtype=np.float32), "L"


def matriz_vazia(altura, largura, modo, dtype=np.float32):
    if modo == "L":
        return np.zeros((altura, largura), dtype=dtype)

    return np.zeros((altura, largura, 3), dtype=dtype)


def matriz_para_imagem(matriz, modo):
    matriz_uint8 = matriz.astype(np.uint8)
    return Image.fromarray(matriz_uint8)
