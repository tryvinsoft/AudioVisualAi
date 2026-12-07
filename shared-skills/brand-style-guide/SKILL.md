---
name: brand-style-guide
description: Transforma uma marca já analisada em identidade visual reutilizável e combina essa identidade com folhas de estilo; use para manter cor, fonte e voz coerentes entre vídeos da mesma marca.
---

Leia `STUDIO.md`. Se ainda não houver evidências da marca, execute antes `brand-analysis`, que preenche `BRAND.md`; esta skill não repete a pesquisa.

Duas peças separadas: a **identidade** (`schemas/visual-identity.schema.json`) diz de quem é o vídeo, e a **folha de estilo** diz como ele é editado. Assim uma marca usa várias folhas e uma folha serve a várias marcas.

1. Crie `projetos/NOME/identidade.json` a partir de `biblioteca/estilos-visuais/neutro-grafite.json`. Em `origem`, aponte a evidência de cada valor; o que não foi confirmado é proposta.
2. Escolha uma única cor de destaque e reserve-a ao ponto que pede atenção. Texto e fundo precisam de contraste mínimo de 4,5, conferido pelo comando.
3. Em `fontes.arquivo`, use somente fonte com licença registrada. Sem arquivo, o estúdio usa a fonte padrão.
4. Preencha voz da marca e o que evitar, com exemplos reais de comunicação.
5. Confira a combinação e um componente antes de produzir:

```bash
python3 -m studio style-show --sheet comercial-saas --identity projetos/NOME/identidade.json
python3 -m studio effect-render cartao-informativo teste.mp4 --options '{"fundo": "#14181f", "destaque": "#f2b544"}'
```

Identidade de cliente fica na produção. Só vai para `biblioteca/estilos-visuais/` a identidade própria e sem marca de terceiros. A marca do usuário já está lá como `tryvinsoft` e `tryvinsoft-claro`; logos, fonte e regras em `biblioteca/marcas/tryvinsoft/MARCA.md`. Ajustes de ritmo para a marca entram por `--set` e são anotados em DECISIONS da produção; se servirem a outros vídeos, crie uma folha nova.
