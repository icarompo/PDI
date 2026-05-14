import numpy as np

from pdi_utils import clamp_8bits, imagem_para_matriz, matriz_para_imagem, matriz_vazia


NOME_AMIGAVEL = "03: Operações Aritméticas e Geométricas (Aritméticas)"
DESCRICAO = "Adicao e subtracao com saturacao em 8 bits."
REQUER_SEGUNDA_IMAGEM = True

CONFIGURACOES = [
    {
        "nome": "operacao",
        "label": "Operacao",
        "tipo": "select",
        "opcoes": ["Adicao", "Subtracao"],
        "valor_padrao": "Adicao",
    }
]

def preparar_imagens(imagem_a, imagem_b):
    if imagem_b is None:
        raise ValueError("As operacoes aritmeticas exigem uma segunda imagem.")

    if imagem_a.size != imagem_b.size:
        raise ValueError("As duas imagens precisam ter o mesmo tamanho para operacoes aritmeticas.")

    preservar_cores = imagem_a.mode != "L" or imagem_b.mode != "L"
    matriz_a, modo = imagem_para_matriz(imagem_a, preservar_cores=preservar_cores)
    matriz_b, _ = imagem_para_matriz(imagem_b, preservar_cores=preservar_cores)
    return matriz_a, matriz_b, modo


def processar(imagem_pil, configuracao=None, imagem_auxiliar=None):
    if configuracao is None:
        configuracao = {}

    operacao = configuracao.get("operacao", "Adicao")
    matriz_a, matriz_b, modo = preparar_imagens(imagem_pil, imagem_auxiliar)
    altura, largura = matriz_a.shape[:2]
    resultado = matriz_vazia(altura, largura, modo, dtype=np.uint8)

    for linha in range(altura):
        for coluna in range(largura):
            if modo == "L":
                if operacao == "Adicao":
                    valor = matriz_a[linha, coluna] + matriz_b[linha, coluna]
                else:
                    valor = matriz_a[linha, coluna] - matriz_b[linha, coluna]

                resultado[linha, coluna] = clamp_8bits(valor)
            else:
                for canal in range(3):
                    if operacao == "Adicao":
                        valor = matriz_a[linha, coluna, canal] + matriz_b[linha, coluna, canal]
                    else:
                        valor = matriz_a[linha, coluna, canal] - matriz_b[linha, coluna, canal]

                    resultado[linha, coluna, canal] = clamp_8bits(valor)

    if operacao == "Adicao":
        sufixo = "adicao"
    else:
        sufixo = "subtracao"

    return matriz_para_imagem(resultado, modo), sufixo
