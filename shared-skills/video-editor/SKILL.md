---
name: video-editor
description: Organiza cortes, mídia e sincronização em uma produção do estúdio; use para editar material bruto ou revisar sua timeline comum.
---

Leia `STUDIO.md` e os documentos de continuidade da produção. Trabalhe na raiz do repositório. Inspecione as mídias com `python3 -m studio probe CAMINHO` antes de definir cortes. Preserve originais; registre origem, licença, papel, caminho e identificação de cada recurso em assets.json.

Traduza a montagem para timeline.json e seus schemas: cenas e eventos têm IDs estáveis e intervalos em frames no FPS comum do projeto. Documente cortes, trilhas, legendas e transições. Áudio deve coincidir com os contatos e acontecimentos visuais; mantenha narração inteligível sobre música e efeitos.

Ao corrigir um trecho, altere sua cena sem reconstruir estados ou trocar IDs desnecessariamente. Valide a produção e renderize o preview da cena, quando aplicável:

```bash
python3 -m studio validate projetos/NOME
python3 -m studio render projetos/NOME --scene ID
```

Confirme as capacidades efetivas do renderer antes de inserir recursos novos; o formato universal pode representar mais eventos que a primeira integração sabe executar. Registre limitações encontradas em HANDOFF.md. Atualize decisões e checkpoint com o motivo do corte, os testes executados e o próximo ajuste. Não declare qualidade narrativa ou sincronização de fala aprovada somente porque FFmpeg produziu um arquivo.
