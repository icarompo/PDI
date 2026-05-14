import math

import numpy as np

from pdi_utils import clamp_8bits, imagem_para_matriz, matriz_para_imagem, matriz_vazia


NOME_AMIGAVEL = "03: Operações Aritméticas e Geométricas (Geométricas)"
DESCRICAO = "Espelhamento por mapeamento inverso."


CONFIGURACOES = [
    {
        "nome": "operacao",
        "label": "Operacao",
        "tipo": "select",
        "opcoes": ["Espelhamento Horizontal", "Espelhamento Vertical"],
        "valor_padrao": "Espelhamento Horizontal",
    },
]


def espelhar_horizontal(matriz, modo):
    altura, largura = matriz.shape[:2]
    resultado = matriz_vazia(altura, largura, modo, dtype=np.uint8)

    for linha in range(altura):
        for coluna in range(largura):
            origem_x = largura - 1 - coluna

            if modo == "L":
                resultado[linha, coluna] = clamp_8bits(matriz[linha, origem_x])
            else:
                for canal in range(3):
                    resultado[linha, coluna, canal] = clamp_8bits(matriz[linha, origem_x, canal])

    return resultado


def espelhar_vertical(matriz, modo):
    altura, largura = matriz.shape[:2]
    resultado = matriz_vazia(altura, largura, modo, dtype=np.uint8)

    for linha in range(altura):
        origem_y = altura - 1 - linha

        for coluna in range(largura):
            if modo == "L":
                resultado[linha, coluna] = clamp_8bits(matriz[origem_y, coluna])
            else:
                for canal in range(3):
                    resultado[linha, coluna, canal] = clamp_8bits(matriz[origem_y, coluna, canal])

    return resultado


def processar(imagem_pil, configuracao=None, imagem_auxiliar=None):
    if configuracao is None:
        configuracao = {}

    operacao = configuracao.get("operacao", "Espelhamento Horizontal")
    angulo = int(configuracao.get("angulo", 90))
    matriz, modo = imagem_para_matriz(imagem_pil, preservar_cores=True)

    if operacao == "Espelhamento Horizontal":
        resultado = espelhar_horizontal(matriz, modo)
        sufixo = "espelhamento_horizontal"
    elif operacao == "Espelhamento Vertical":
        resultado = espelhar_vertical(matriz, modo)
        sufixo = "espelhamento_vertical"

    return matriz_para_imagem(resultado, modo), sufixo
