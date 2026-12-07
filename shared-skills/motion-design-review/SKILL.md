---
name: motion-design-review
description: Revisa o acabamento de motion graphics, interfaces, mapas e produto animado com foco em intenção, curvas, continuidade, marca, leitura e sincronização.
---

Use `STUDIO.md` e `shared-skills/quality-control/SKILL.md` para controle técnico e evidências; esta skill acrescenta a revisão de motion design. Compare briefing, storyboard atual, fonte editável, timeline e preview.

```bash
python3 -m studio validate projetos/NOME
python3 -m studio probe CAMINHO_DO_PREVIEW
python3 -m studio qc CAMINHO_DO_PREVIEW
```

Os comandos verificam aspectos técnicos; eles não certificam acabamento artístico. Observe o vídeo e inspecione frames de antecipação, movimento mais rápido, cruzamento de cenas, acomodação e quadro final. Registre os limites da percepção disponível, inclusive quando não puder ouvir.

Avalie intenção e hierarquia: o olhar encontra a informação certa, a transformação é compreensível e a câmera revela algo? Examine easing, peso, sobreposição, pausas e continuidade de posição, escala e velocidade. Movimento simples de texto ou imagem pode servir como teste de engenharia, mas não comprova o acabamento profissional solicitado.

Revise por tipo de produção: fontes e distinção entre regiões e rotas nos mapas; fidelidade do produto e condições comerciais no e-commerce; dados, estados e funcionalidades reais no software; proporções, materiais, reflexos e contato na apresentação 3D. Uma simulação ou proxy deve continuar identificado como tal.

Confira leitura no tamanho final: contraste, quebras, glifos, áreas seguras, tempo do CTA e elementos escondidos. Blur, profundidade de campo e efeitos não podem apagar a mensagem. Compare locução, cliques, impactos, transições e marcos numéricos com a timeline. Não aprove sincronização de fala apenas com metadados.

Para cada problema registre cena, intervalo de frames, evidência, impacto e correção concreta. Após corrigir a fonte, valide e gere o preview com `motion-prepare`, ou use `render --scene ID` pelo procedimento comum para um trecho isolado. Atualize TASKS, DECISIONS e HANDOFF pelo fluxo comum. Diferencie aprovado tecnicamente, revisado visualmente, pendente de audição e aprovado pelo usuário; a exportação final continua dependente da aprovação do storyboard atual.
