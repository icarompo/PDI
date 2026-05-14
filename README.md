# Framework Modular de PDI

## Arquitetura do Sistema

O projeto foi desenvolvido seguindo princípios de Engenharia de Software, adotando o padrão de **Arquitetura Baseada em Plugins (Microkernel)**. A abordagem modular permite que cada função seja implementada como um plugin independente, facilitando a manutenção e escalabilidade do sistema.

Extensibilidade via `importlib`: O core do sistema utiliza reflexão para injetar novos módulos contidos no diretório `modulos/` em tempo de execução.

## Módulos Implementados

- Interpolação Bilinear e por Vizinhança
- Filtros de Média e Laplaciano
- Operações Geométricas e Aritméticas
- Transformações de Cor 
- Rotulagem

## Rodando o Projeto

1. Crie e ative um ambiente virtual:

```bash
python -m venv venv
source venv/bin/activate
```

2. Instale as dependencias:

```bash
pip install -r requirements.txt
```

3. Execute a aplicacao:

```bash
streamlit run app.py
```
