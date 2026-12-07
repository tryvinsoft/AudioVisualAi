---
name: storyboard
description: Constrói ou revisa storyboard e animatic de uma produção existente, preparando uma versão concreta para aprovação antes da produção definitiva.
---

Leia `STUDIO.md`, o roteiro, a Story Bible e o estado completo da produção. Use `python3 -m studio status projetos/NOME` para localizar a etapa atual. Trabalhe a partir da raiz do repositório.

Planeje cada cena com identificador estável, intervalo de frames, enquadramento, ambiente, personagens, ação, expressão, câmera, luz, narração ou diálogo, legenda, SFX, transição e keyframe ou descrição visual. Use o FPS do projeto; intervalos são início inclusivo e fim exclusivo. Diferencie keyframes provisórios de recursos aprovados.

Cada plano deve revelar algo, alterar a situação ou transmitir emoção. Evite sequências de imagens imóveis com narração. Verifique continuidade de roupas, objetos, posições, luz e regras do universo. Descreva os eventos sonoros no frame da ação visual e reserve tempo para reações.

Represente as cenas na `timeline.json` conforme `schemas/` e valide:

```bash
python3 -m studio validate projetos/NOME
python3 -m studio render projetos/NOME
```

O segundo comando produz um preview técnico dentro das capacidades do renderer instalado; eventos não suportados precisam ser tratados antes de declarar equivalência com a intenção criativa. Apresente storyboard e preview ao usuário. Registre a referência da aprovação e sua versão no estado persistente quando houver resposta explícita. Uma revisão relevante exige nova aprovação antes do resultado definitivo.
