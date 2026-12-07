---
name: editorial-motion-graphics
description: Planeja e produz explicativos documentais com colagens, mapas, datas, gráficos e tipografia editorial; use para narrativa factual em motion design.
---

Use `shared-skills/video-director/SKILL.md` para briefing e continuidade, `shared-skills/storyboard/SKILL.md` para aprovação e `STUDIO.md` para regras comuns. Os comandos partem da raiz do repositório.

Leia o estudo creditado a @o.bonatti em `referencias/prompts/motion-graphics/01-editorial-documentary.md`. Reaproveite sua gramática de mapa, colagem e revelação para uma narrativa original. Fatos, datas, retratos e limites territoriais precisam de fontes e direitos registrados; o prompt de referência não verifica os fatos de uma nova produção.

```bash
python3 -m studio motion-select --idea "Explicativo documental sobre o tema fornecido"
python3 -m studio motion-init NOME --title "Título" --idea "Tema e mensagem" --template editorial-documentary
```

Inspecione a saída do comando e edite timeline.json, nas cenas com `source: motion` e configuração `motion`; não crie outra timeline. Defina contexto, evento central e transformação, com textos curtos e quadro final legível. Coordene contornos, datas, retratos, marca-texto e câmera em camadas: cada entrada deve explicar uma relação ou revelar informação. Preserve a distinção entre território e rota nos mapas. Para essa composição use `animated-maps` e `kinetic-typography` somente quando necessários.

No storyboard indique keyframes, intervalos em frames, locução, pausas, SFX de papel e marcações. Gere a locução antes de congelar a duração das animações de fala. Se os insumos factuais ainda faltam, identifique o resultado como teste gráfico com conteúdo provisório.

```bash
python3 -m studio validate projetos/NOME
python3 -m studio motion-prepare projetos/NOME
```

`motion-prepare` gera um preview com o adaptador instalado; ele não pesquisa história nem certifica cartografia. Para corrigir apenas uma cena, use `render projetos/NOME --scene ID` conforme a skill `rendering`. Revise o preview por `motion-design-review`, registre limitações e só exporte definitivamente pelo procedimento comum após aprovação humana do storyboard atual. Preserve fonte, assets, referências e créditos.
