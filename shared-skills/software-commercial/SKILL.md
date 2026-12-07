---
name: software-commercial
description: Cria comerciais de software com demonstração de funcionalidades reais, interface editável, cursores, digitação e narrativa de produto.
---

Siga `STUDIO.md`, `shared-skills/video-director/SKILL.md` e `shared-skills/storyboard/SKILL.md`. Leia `referencias/prompts/motion-graphics/03-software-advertisement.md` e mantenha o crédito da referência a @o.bonatti.

Obtenha telas autorizadas, funcionalidades verificadas, identidade e mensagem. Para vídeo de referência use `reference-video-analysis`; para site ou aplicação use `brand-analysis`. A demonstração deve provar a relação entre problema e benefício. Uma interface conceitual deve ser identificada como proposta; não anuncie operações inexistentes como reais.

```bash
python3 -m studio motion-select --idea "Comercial de software com demonstração de interface"
python3 -m studio motion-init NOME --title "Comercial da plataforma" --idea "Problema, recurso real e mensagem" --template software-advertisement
```

O identificador de CLI é `software-advertisement`; o material de referência também chama o caso de `software-reference-ad`. Use o identificador aceito pelo CLI, sem presumir aliases.

Estruture problema → convergência para solução → demonstração → benefício → CTA. Reconstrua a interface em elementos independentes quando os direitos e insumos permitirem: cartões, menus, campos, cursores e rótulos. Use `ui-animation` para estados e `kinetic-typography` para mensagens. Se um notebook fizer parte da história, use `product-3d-animation` e confirme que existe um backend 3D funcional antes de prometer geometria real.

Adapte todos os rótulos e larguras ao idioma solicitado, mantendo dados e tarefas coerentes entre cenas. Não reproduza uma sequência, asset ou marca de terceiro como campanha final sem a autorização pertinente. Preserve o estudo da gramática visual e desenvolva uma direção própria.

Prepare e renderize o preview com o fluxo comum de motion. Compare cada interação com a fonte funcional, confira continuidade dos dados, sincronização da fala, leitura e CTA. Registre explicitamente interações simuladas, ferramentas pendentes e limitações do preview antes da revisão por `motion-design-review`.
