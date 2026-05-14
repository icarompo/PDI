import numpy as np
from PIL import Image


NOME_AMIGAVEL = "Binarizacao (Limiar 127)"


def processar(imagem_pil, configuracao=None, imagem_auxiliar=None):
    matriz = np.array(imagem_pil.convert("L"))
    altura, largura = matriz.shape
    resultado = np.zeros((altura, largura), dtype=np.uint8)

    for linha in range(altura):
        for coluna in range(largura):
            if matriz[linha, coluna] > 127:
                resultado[linha, coluna] = 255
            else:
                resultado[linha, coluna] = 0

    return Image.fromarray(resultado), "binarizacao"
