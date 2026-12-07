---
name: product-3d-animation
description: Planeja e prepara apresentação tridimensional de produto ou dispositivo com geometria, materiais, câmera e continuidade; distingue render 3D de proxy em 2,5D.
---

Use `STUDIO.md`, `shared-skills/video-director/SKILL.md` e `shared-skills/storyboard/SKILL.md`. Leia o caso creditado a @o.bonatti em `referencias/prompts/motion-graphics/04-product-3d.md`.

Reúna dimensões, fotos autorizadas, materiais, marca, modelo 3D quando disponível e funcionalidades comprovadas. Determine quais superfícies são observadas e quais são aproximações; não prometa reconstrução fiel de lados ausentes.

```bash
python3 -m studio motion-select --idea "Apresentação premium de produto físico em 3D"
python3 -m studio motion-init NOME --title "Apresentação de produto" --idea "Produto e mensagem" --template product-3d
python3 -m studio doctor
```

O template seleciona planejamento e composição; um preview de formas ou recortes não comprova modelagem 3D, PBR ou câmera orbital real. Confira adaptador, versão, dependências e teste prático de Blender ou Three.js antes de executar a parte tridimensional. Se o backend estiver indisponível, mantenha um proxy explicitamente identificado e registre a pendência.

Construa geometria com unidades e proporções consistentes, espessura, cantos, normais e elementos legíveis. Separe modelo, materiais, luzes, câmera, interface e textos. Use `product-lighting` para o rig de estúdio e `ui-animation` somente para funcionalidades reais. Armazene a cena e o script-fonte para reprodução, sem alterar projetos de terceiros desnecessariamente.

Planeje macro/revelação → relação com dispositivo quando existir → interação → recomposição/hero shot. Faça câmera, produto e painéis compartilharem referências de movimento; limite profundidade de campo para preservar marca e leitura. Defina os marcos na timeline comum e adapte clips produzidos pelo backend validado.

Prepare o preview, revise geometria, materiais, reflexos, contatos, curvas e consistência entre planos com `motion-design-review`. Use a skill `rendering` para montagem e exportação aprovada, preservando arquivos editáveis e declarando as aproximações do modelo.
