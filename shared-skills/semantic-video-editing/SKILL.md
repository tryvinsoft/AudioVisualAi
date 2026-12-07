---
name: semantic-video-editing
description: Escolhe motion graphics, B-roll e sons pelo sentido da narração e os sincroniza com a transcrição; use para editar uma gravação falada em uma produção com motivo para cada inserção.
---

Leia `STUDIO.md`, `conhecimento/tecnicas-de-edicao/EDICAO-SEMANTICA.md` e o workflow indicado pela folha de estilo. Corrija a transcrição antes: ela decide o texto que vai à tela.

Comece pelas regras e depois acrescente o que exige interpretação:

```bash
python3 -m studio semantic-plan DIR/transcript.json --sheet FOLHA
python3 -m studio edit-init SLUG --title "Título" --video gravacao.mp4 --transcript DIR/transcript.json \
  --source "origem" --license "direitos" --sheet FOLHA --identity IDENTIDADE --cues cues.json
python3 -m studio render projetos/SLUG
```

As regras reconhecem menções explícitas: pasta, aplicativo, valor, etapas em ordem, passo numerado, transformação, comparação, digitação e pedido de comentário. O sentido é trabalho seu, em `cues.json`:

```json
[{"ancora": "três erros", "ate": "fim do contrato", "efeito": "lista-progressiva",
  "opcoes": {"itens": ["Prazo", "Multa"], "tempos": ["prazo", "multa"]},
  "motivo": "Enumera os erros quando cada um é dito"}]
```

`ancora` é um trecho literal da fala; `ocorrencia` escolhe entre repetições; `ate` fixa a saída; textos em `tempos` viram o instante em que são ditos. Consulte parâmetros com `effect-show ID`. B-roll vai em `--broll`, com `arquivo`, `ancora`, `duracao_s`, `origem`, `licenca` e `motivo`.

Regras de decisão:

- Sem motivo que caiba numa frase, não insira. Trecho sem motion é escolha válida.
- Uma inserção por vez. Ela entra quando a ideia é dita e sai quando a ideia termina.
- Números vêm da fala e precisam ser conferidos na fonte. Não complete valores que ninguém disse.
- Objetos citados aparecem como são: captura real e autorizada em vez de imitação.
- Não cubra rosto, mãos que demonstram algo ou legenda. O estúdio desvia a legenda de componentes, mas não detecta rostos: confira os frames.

Leia `storyboard/STORYBOARD.md`, resolva “Para decidir”, gere o preview e olhe entrada, meio e saída de cada inserção. Apresente ao usuário; só a aprovação dele libera `--final`.
