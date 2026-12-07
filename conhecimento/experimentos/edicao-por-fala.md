---
id: experimento-edicao-por-fala-v1
titulo: Edição completa a partir da fala
tipo: experimento
categoria: experimentos
descricao: Gravação sintética cortada, animada, legendada e renderizada pela folha de tutorial.
tags:
- edicao
- transcricao
- sincronizacao
ferramentas:
- Whisper
- Piper
- Pillow
- FFmpeg
fontes:
- ../testes/test_editing.py
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: testado
dependencias:
- tech-cortes-de-fala
- tech-edicao-semantica
projetos: []
testes:
- testes/test_editing.py
limitacoes:
- Voz sintética; gravação humana pendente.
- Sem avaliação por audição.
agente_responsavel: claude
folhas:
- tutorial-em-passos
identidades:
- neutro-grafite
efeitos:
- fluxograma
- contador
- transformacao
- palavras-cineticas
- legenda-palavra
skills:
- smart-cutting
- semantic-video-editing
workflows:
- tutorial
---

# Edição completa a partir da fala

Objetivo: verificar se a transcrição local basta para cortar e animar sem trabalho manual.

## Entrada

Voz Piper com sete frases em 24 s, pausas de até 1,2 s, uma tomada abandonada e repetida e 2,5 s de imagem congelada. Pessoa esquemática desenhada por código. Folha `tutorial-em-passos`, identidade `neutro-grafite`, Whisper tiny.

## Resultado

- 24,0 s viraram 13,9 s. A tomada abandonada e as seis pausas longas saíram.
- A retranscrição do vídeo editado trouxe todas as frases mantidas, sem palavra cortada.
- Entraram `fluxograma`, `contador` e `transformacao`, cada um na frase correspondente, além de texto cinético sobre parte do trecho congelado.
- O preview 1080×1920 passou no QC e os frames foram inspecionados.

## Erros e soluções

| Problema | Solução |
|---|---|
| Tomada repetida não foi reconhecida: a primeira palavra caiu na frase anterior | Distribuir palavras em ordem entre frases medidas, com peso da pontuação |
| Palavras espremidas em 60 ms | Ajuste proporcional à fala; sem relação confiável, pelo tamanho das palavras |
| Legenda sobre o fluxograma | Medir a faixa pintada pelo componente e desviar; sem espaço, pausar |
| “cria” transcrito como “criou” foi para a tela | Sem correção automática: revisar a transcrição antes |

## Limites

Voz limpa e sintética, sem ruído de sala. Ninguém ouviu o resultado. O CTA não foi reconhecido porque “guia” foi transcrito como “aí”; o sistema não inventou a palavra.

Conexões: [[tecnicas-de-edicao/CORTES-DE-FALA]] · [[tecnicas-de-edicao/EDICAO-SEMANTICA]] · [[efeitos-visuais/BIBLIOTECA]] · [[experimentos/ffmpeg-timeline]] · [[ferramentas/whisper]] · [[HOME]].
