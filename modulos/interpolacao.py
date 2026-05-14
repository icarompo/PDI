import math

import numpy as np

from pdi_utils import clamp_8bits, imagem_para_matriz, matriz_para_imagem, matriz_vazia


NOME_AMIGAVEL = "01: Interpolação (Vizinho e Bilinear)"
DESCRICAO = "Redimensionamento por vizinho mais proximo ou bilinear."


def obter_configuracoes(imagem_pil):
    largura, altura = imagem_pil.size

    return [
        {
            "nome": "metodo",
            "label": "Metodo",
            "tipo": "select",
            "opcoes": ["Vizinho Mais Proximo", "Bilinear"],
            "valor_padrao": "Vizinho Mais Proximo",
        },
        {
            "nome": "nova_largura",
            "label": "Nova largura",
            "tipo": "number",
            "min_value": 1,
            "max_value": max(1, largura * 4),
            "valor_padrao": largura,
            "step": 1,
        },
        {
            "nome": "nova_altura",
            "label": "Nova altura",
            "tipo": "number",
            "min_value": 1,
            "max_value": max(1, altura * 4),
            "valor_padrao": altura,
            "step": 1,
        },
    ]


def mapear_coordenada(indice_destino, tamanho_origem, tamanho_destino):
    if tamanho_origem <= 1 or tamanho_destino <= 1:
        return 0.0

    return indice_destino * (tamanho_origem - 1) / (tamanho_destino - 1)


def redimensionar_vizinho(matriz, modo, nova_altura, nova_largura):
    altura_origem, largura_origem = matriz.shape[:2]
    resultado = matriz_vazia(nova_altura, nova_largura, modo, dtype=np.uint8)

    for linha in range(nova_altura):
        origem_y = round(mapear_coordenada(linha, altura_origem, nova_altura))

        if origem_y >= altura_origem:
            origem_y = altura_origem - 1

        for coluna in range(nova_largura):
            origem_x = round(mapear_coordenada(coluna, largura_origem, nova_largura))

            if origem_x >= largura_origem:
                origem_x = largura_origem - 1

            if modo == "L":
                resultado[linha, coluna] = clamp_8bits(matriz[origem_y, origem_x])
            else:
                for canal in range(3):
                    resultado[linha, coluna, canal] = clamp_8bits(matriz[origem_y, origem_x, canal])

    return resultado


def redimensionar_bilinear(matriz, modo, nova_altura, nova_largura):
    altura_origem, largura_origem = matriz.shape[:2]
    resultado = matriz_vazia(nova_altura, nova_largura, modo, dtype=np.uint8)

    for linha in range(nova_altura):
        origem_y = mapear_coordenada(linha, altura_origem, nova_altura)
        y0 = int(math.floor(origem_y))
        y1 = min(y0 + 1, altura_origem - 1)
        dy = origem_y - y0

        for coluna in range(nova_largura):
            origem_x = mapear_coordenada(coluna, largura_origem, nova_largura)
            x0 = int(math.floor(origem_x))
            x1 = min(x0 + 1, largura_origem - 1)
            dx = origem_x - x0

            peso_superior_esquerdo = (1 - dx) * (1 - dy)
            peso_superior_direito = dx * (1 - dy)
            peso_inferior_esquerdo = (1 - dx) * dy
            peso_inferior_direito = dx * dy

            if modo == "L":
                valor = (
                    matriz[y0, x0] * peso_superior_esquerdo
                    + matriz[y0, x1] * peso_superior_direito
                    + matriz[y1, x0] * peso_inferior_esquerdo
                    + matriz[y1, x1] * peso_inferior_direito
                )
                resultado[linha, coluna] = clamp_8bits(valor)
            else:
                for canal in range(3):
                    valor = (
                        matriz[y0, x0, canal] * peso_superior_esquerdo
                        + matriz[y0, x1, canal] * peso_superior_direito
                        + matriz[y1, x0, canal] * peso_inferior_esquerdo
                        + matriz[y1, x1, canal] * peso_inferior_direito
                    )
                    resultado[linha, coluna, canal] = clamp_8bits(valor)

    return resultado


def processar(imagem_pil, configuracao=None, imagem_auxiliar=None):
    if configuracao is None:
        configuracao = {}

    metodo = configuracao.get("metodo", "Vizinho Mais Proximo")
    nova_largura = int(configuracao.get("nova_largura", imagem_pil.width))
    nova_altura = int(configuracao.get("nova_altura", imagem_pil.height))

    matriz, modo = imagem_para_matriz(imagem_pil, preservar_cores=True)

    if metodo == "Vizinho Mais Proximo":
        resultado = redimensionar_vizinho(matriz, modo, nova_altura, nova_largura)
        sufixo = "interpolacao_vizinho"
    else:
        resultado = redimensionar_bilinear(matriz, modo, nova_altura, nova_largura)
        sufixo = "interpolacao_bilinear"

    return matriz_para_imagem(resultado, modo), sufixo
