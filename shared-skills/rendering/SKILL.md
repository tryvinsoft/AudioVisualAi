---
name: rendering
description: Gera previews ou exportações de uma produção do estúdio pela timeline comum, respeitando capacidades do adaptador e aprovação do storyboard.
---

Leia `STUDIO.md` e o estado completo da produção. Confira recursos com `python3 -m studio doctor` e valide `python3 -m studio validate projetos/NOME`. Execute comandos a partir da raiz do repositório. Consulte as capacidades e limitações do renderer no README antes de escolher eventos da timeline.

Comece pelo preview ou trecho necessário:

```bash
python3 -m studio render projetos/NOME
python3 -m studio render projetos/NOME --scene ID
```

Antes da exportação, confira a aprovação explícita do usuário referente à versão atual do storyboard e os resultados de controle de qualidade. Quando esses requisitos forem satisfeitos, use:

```bash
python3 -m studio render projetos/NOME --final
```

Não modifique approvals.json para contornar a verificação. Eventos sem suporte devem resultar em limitação explícita ou implementação de adaptador; não os omita silenciosamente. Inspecione o vídeo resultante com `python3 -m studio probe CAMINHO`. Registre duração, resolução, codecs, comando, versão da ferramenta e artefatos no checkpoint. Diferencie render técnico concluído de qualidade audiovisual revisada. Não substitua originais nem inicie downloads de modelos grandes para resolver uma limitação de renderização.
