# Vários ângulos com uma câmera parada

Guia de escolha, custos e próximos passos. Consulta de preços, modelos e licenças em 2026-12-07; confira de novo antes de usar. Crédito da ideia original: Gabriel Adamuchi, em [referencias/kairogen](../referencias/kairogen/README.md).

## Qual caminho usar

| Caminho | Custo | Onde roda | O que entrega | Estado |
|---|---|---|---|---|
| Recorte local | Grátis | PC atual | Planos aberto, médio, close, mãos e perspectiva aparente, com rosto e fala reais | Testado com personagem desenhado; falta gravação humana |
| Própria GPU | Grátis, com download de 35 a 40 GB | Outro PC, com placa de 12 GB | Ângulo novo, em trechos de até 5 s e cerca de 960×544 | Código no [PR 8](https://github.com/tryvinsoft/AudioVisualAi/pull/8), testado só com gerador simulado |
| IA paga | Cerca de US$ 9 por 10 s em 720p e US$ 23 em 1080p, por tentativa | Serviço externo | Ângulo, luz e cenário novos | Só o preparo dos arquivos; nenhum modelo chamado |

Comece pelo recorte. Use a própria GPU para poucos trechos em que o ângulo novo faça diferença. Deixe a IA paga para quando houver orçamento aprovado.

## 1. Recorte local

Grave com a câmera fixa, em plano aberto, com áudio limpo e em 4K. Em 1080p, o close costuma ser descartado por falta de nitidez. O recorte não mostra o que a câmera não viu.

`angle-plan` calcula os planos e `edit-init --angles` monta o vídeo. O passo a passo está na skill [multi-angle-editing](../shared-skills/multi-angle-editing/SKILL.md), e as regras e erros já resolvidos, na [nota da técnica](../conhecimento/tecnicas-de-edicao/UMA-CAMERA-VARIOS-ANGULOS.md).

## 2. Própria GPU

### Modelos comparados

Comparação por leitura de páginas e código. Nenhum modelo foi baixado ou executado.

| Opção | Memória | O que faz | Limites |
|---|---|---|---|
| [WanGP](https://github.com/deepbeepmeep/WanGP) com LTX-2.3 e [CrossView](https://huggingface.co/Cseti/LTX2.3-22B_IC-LoRA-CrossView-Prompt) | O WanGP declara LTX-2 a partir de cerca de 10 GB de VRAM; a comunidade recomenda 32 GB de RAM | Segunda câmera, com ângulo, altura e distância escolhidos | Versão 0.9, prova de conceito; até cerca de 60° |
| [ReAngle](https://github.com/Tekholms-LW/ReAngle) | Declara 12 a 16 GB; medido só em 16 GB, com pico de 15,3 GB | Órbita de 10 a 20° | 352×640, até 5 s; o rosto muda ao longo do clipe |
| [ReCamMaster 1.3B](https://huggingface.co/KlingTeam/ReCamMaster-Wan2.1) | Modelo leve, sem número confirmado | Movimento de câmera sobre o take | Começa no mesmo ângulo do original e usa só 81 frames |

**Escolha para o primeiro teste: WanGP com LTX-2.3 e CrossView.** Troca o ângulo desde o primeiro frame e é a opção com mais folga declarada em 12 GB. O PC atual não serve para ela: tem 4 GB de VRAM e 7,5 GB de RAM.

### O que esperar

- Não achamos teste do CrossView em placa de 12 GB, nem com pessoa falando. Tempo e qualidade são desconhecidos.
- Mudanças pequenas de ângulo funcionam melhor, e o pedido nem sempre é obedecido.
- Rosto, boca e mãos podem mudar. O script mantém o áudio da gravação original.

### Licenças

- **CrossView:** Apache-2.0.
- **LTX-2:** gratuito, inclusive para uso comercial, abaixo de US$ 10 milhões de faturamento anual.
- **WanGP:** permite uso local e venda das saídas, com crédito. Proíbe revender ou hospedar o programa.

### Antes de instalar

- [ ] Modelo da placa de 12 GB, RAM, espaço livre e sistema do outro PC.
- [ ] Autorização do Thássio para o download de 35 a 40 GB, além do ambiente do WanGP.

### Passo a passo no PC de 12 GB

Roteiro ainda não executado. Os comandos do estúdio abaixo só existem na branch do PR 8.

1. Instale o WanGP pelo [guia oficial](https://github.com/deepbeepmeep/WanGP#readme), com o instalador ou manualmente. Os ajustes do estúdio foram conferidos no código do commit `58031cd9`; versões novas podem mudar os campos.
2. Baixe `LTX2.3-22B_IC-LoRA-CrossView-Prompt_v0.9_13700.safetensors` da [página do CrossView](https://huggingface.co/Cseti/LTX2.3-22B_IC-LoRA-CrossView-Prompt) para `loras/ltx2/`, dentro da pasta do WanGP. O FFmpeg também precisa estar instalado.
3. No estúdio, abra a branch `claude/angulos-gpu-local` e prepare os trechos. Esta etapa não usa GPU e pode ser feita no PC atual:

```bash
python3 -m studio refilm-plan take.mp4 --engine local --output-dir refilmagem-local --cameras lateral-esquerda,close,lateral-direita
```

4. Leve a pasta `refilmagem-local` e o arquivo `scripts/refilm_local.py` para o PC de 12 GB. Valide um trecho, sem gerar:

```bash
python3 scripts/refilm_local.py refilmagem-local PASTA_DO_WANGP --python PYTHON_DO_WANGP --only trecho-01 --dry-run
```

5. Repita sem `--dry-run`. A primeira geração baixa os modelos. O resultado é `trecho-01-refilmado.mp4`.
6. Compare rosto, boca e mãos com o original. Anote placa, RAM, VRAM máxima, tempo e defeitos na [nota da técnica](../conhecimento/tecnicas-de-edicao/UMA-CAMERA-VARIOS-ANGULOS.md). Só então gere os demais trechos e decida o merge do PR 8.

## 3. IA paga

O Seedance 2.5 custava na [fal](https://fal.ai/models/bytedance/seedance-2.5/us/reference-to-video) cerca de US$ 0,47 por segundo em 720p e US$ 1,16 em 1080p. Com vídeo de referência, a cobrança soma entrada e saída; por isso 10 s de resultado pagam 20 s. O Thássio considerou esse caminho caro.

`refilm-plan` corta o take em trechos de 10 a 20 s e escreve os prompts, sem enviar nada. Antes de gerar, é preciso conferir o preço do dia, ter autorização de custo com teto e o consentimento de quem aparece para enviar o rosto ao serviço.

## O que falta

1. Uma gravação real, aberta e em 4K, para testar o recorte.
2. Os dados do outro PC e o sim para o download.
3. Um primeiro trecho gerado na placa de 12 GB, com medições.
