# Fala para a câmera

Base dos workflows de gravação falada. [Tutorial](../tutorial/README.md), [Reels](../reels/README.md) e [podcast](../podcast/README.md) descrevem só o que muda. Folhas: `talking-head` e `institucional`, entre outras listadas por `style-list`.

1. **Transcrever.** `python3 -m studio transcribe gravacao.mp4 DIR`. Corrija nomes e termos em `transcript.json`: o modelo local pequeno erra, e o erro iria para a tela.
2. **Escolher folha e identidade.** `style-show --sheet talking-head --identity neutro-grafite`. Ajuste o que a gravação pedir com `--set secao.campo=valor`.
3. **Planejar cortes.** `cut-plan gravacao.mp4 --transcript DIR/transcript.json --sheet talking-head`. Leia `removed`, `review` e `warnings`; ouça as tomadas descartadas.
   Com câmera parada e quadro aberto, calcule antes os ângulos desta gravação com `angle-plan` e passe `--angles angulos.json` aqui e na montagem. Veja a skill `multi-angle-editing`.
4. **Planejar o motion.** `semantic-plan DIR/transcript.json --sheet talking-head`. Escreva as marcas que exigem interpretação em `cues.json` e rode de novo com `--cues`.
5. **Montar.** `edit-init SLUG --title "…" --video gravacao.mp4 --transcript DIR/transcript.json --source "…" --license "…" --sheet talking-head --cues cues.json`. O original fica intacto; nasce uma produção com storyboard, timeline e `edit-plan.json`.
6. **Decidir as pendências** do storyboard: trechos sem novidade visual, imagem com problema, inserções descartadas.
7. **Preview e revisão.** `render projetos/SLUG`, depois `qc`. Olhe os frames de entrada e saída de cada inserção e ouça cada emenda.
8. **Aprovação do usuário**, e só então `render --final`.

Limites: 30 minutos por gravação no plano de cortes, 100 MiB por arquivo importado, 10 minutos por transcrição local e 120 segundos por edição renderizada.
