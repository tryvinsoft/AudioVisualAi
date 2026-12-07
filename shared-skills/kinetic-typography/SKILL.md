---
name: kinetic-typography
description: Desenvolve texto, palavras e números animados com hierarquia, curvas de movimento e sincronização de fala para uma produção existente.
---

Leia `STUDIO.md` e o storyboard da produção. Reutilize `shared-skills/video-director/SKILL.md` para continuidade e `shared-skills/rendering/SKILL.md` para previews e exportação.

Defina mensagens, tipografia licenciada, pesos, contraste, margens, quebras de linha e tempos de leitura antes de animar. Preserve acentos e valores; não confunda texto publicitário proposto com benefício comercial comprovado. Se houver locução, use sua marcação temporal real em vez de estimar sincronização pela contagem de palavras.

Escolha a unidade que transmite a ideia: bloco, palavra, caractere ou número. Revele informações na ordem da narrativa, com antecipação, aceleração, acomodação e pausa. Evite aplicar a mesma entrada a todos os elementos. Contadores precisam de valor inicial, final, formato e marcos alinhados à fala; a curva visual não deve alterar uma relação numérica afirmada.

Edite a configuração `motion` em timeline.json das cenas `source: motion`, mantendo texto e parâmetros de animação separados dos pixels renderizados. Use apenas componentes e propriedades realmente suportados pelo adaptador. Marque recursos ainda indisponíveis, como uma deformação ou blur específico, antes de preparar o preview.

```bash
python3 -m studio validate projetos/NOME
python3 -m studio render projetos/NOME --scene ID
```

Revise entrada, pico de velocidade, acomodação e pausa em frames individuais. Verifique cortes de glifos, entrelinha, oclusão, contraste e leitura no tamanho de exibição. Motion blur não pode eliminar a mensagem. Compare a fala e os SFX com os marcos da timeline; uma animação de texto por si só não substitui o restante da narrativa visual.
