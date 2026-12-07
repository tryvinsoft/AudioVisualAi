---
name: quality-control
description: Verifica uma produção audiovisual existente com evidências técnicas e revisão criativa, identificando correções antes da exportação.
---

Leia `STUDIO.md`, storyboard aprovado e documentos de continuidade. Na raiz do repositório, execute `python3 -m studio validate projetos/NOME`, `python3 -m studio probe CAMINHO_DO_VIDEO` e `python3 -m studio qc CAMINHO_DO_VIDEO`. Registre comandos, resultados e caminhos dos artefatos, inclusive falhas.

Confira duração e frames, resolução, FPS, streams, clipping, picos, transições, legibilidade e áreas seguras das legendas. Compare frames antes e depois dos cortes para continuidade de personagens, cenário, luz e objetos. Examine pontos de contato dos SFX e marcações da fala. Um arquivo decodificável não comprova naturalidade da voz, lip sync ou qualidade cinematográfica.

Revise ritmo, progressão emocional e intenção dos movimentos a partir do briefing. Classifique cada observação como verificada por ferramenta, verificada por percepção direta ou pendente de revisão humana. Se não conseguir ouvir, não afirme ter escutado; descreva quais medições substituíram parcialmente essa avaliação.

Para cada defeito registre cena, frame ou intervalo, evidência e ajuste sugerido. Corrija, gere preview somente dos trechos afetados quando possível e reavalie. Atualize TASKS.md e HANDOFF.md com pendências; não transforme desconhecidos em aprovação. A exportação definitiva depende das aprovações e critérios documentados do projeto.
