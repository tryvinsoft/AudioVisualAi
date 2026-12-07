# tryvinsoft: identidade visual

Marca do próprio usuário, salva no estúdio a pedido dele em 2026-12-07. Fonte: [pasta Identidade Visual](https://drive.google.com/drive/folders/1u8C-htGvVNJwcZRSxVkIU905eux_BuTm). Em caso de divergência, vale o `originais/guia-rapido.png`.

## Usar em um vídeo

Passe `--identity tryvinsoft` em cenas escuras, a versão principal, ou `--identity tryvinsoft-claro` em cenas claras:

```bash
.venv/bin/python studio.py style-show --sheet comercial-saas --identity tryvinsoft
```

## Cores

| Nome | Hex | Papel | Contraste |
|---|---|---|---|
| Ink | `#16121C` | Fundo escuro, texto sobre Paper | 17,3 com Paper |
| Paper | `#FAF7F2` | Fundo claro, texto sobre Ink | 17,3 com Ink |
| Coral | `#F2552C` | Destaque em fundo claro, botões | 3,2 com Paper: só texto grande |
| Coral claro | `#FF7A50` | Destaque em fundo escuro | 7,2 com Ink |

## Tipografia

Outfit, licença SIL OFL 1.1, em `fonte/`. Peso 600 para títulos e "tryvin", 300 para destaques e "soft", 400 para textos. O estúdio usa `Outfit-SemiBold.ttf` nos efeitos, porque a fonte variável abre no peso mais fino.

## Logo

- Três barras em V empilhadas; a última é coral. SVG em `simbolo/`, com a geometria do componente `Logo.tsx` do site.
- Logo completo só em PNG com fundo, em `originais/`. Para animar, use o SVG e escreva o nome com a Outfit.
- Área livre em volta: metade da altura do símbolo.
- Tamanho mínimo: símbolo com 24 px, logo horizontal com 120 px de largura.
- Logo claro em fundo escuro e vice-versa. Não distorcer nem trocar as cores.

## Textos já usados pela marca

- "Ideias que viram software."
- "Sites · Sistemas · SaaS sob medida"
- "Sites, sistemas e SaaS feitos para crescer."
- Contato nas peças: @tryvin.soft, no direct.

## A confirmar

- Etapas do trabalho: o GitHub lista quatro (Conversa, Protótipo, Desenvolvimento, Entrega) e o site, três (Discovery, Desenvolvimento, Escala).
- Pronúncia de "tryvin" na narração.

## Exemplo

`projetos/tryvin-da-gaveta-ao-ar` usa a identidade em animação, legendas e assinatura.
