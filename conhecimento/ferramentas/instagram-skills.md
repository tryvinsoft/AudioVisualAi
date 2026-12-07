---
id: tool-instagram-skills
titulo: Instagram Skills
tipo: ferramenta
categoria: ferramentas
descricao: Nove skills de legenda, carrossel, gancho, hashtags, planejamento e perfil para Instagram
tags:
- ferramentas
- instagram
ferramentas:
- Instagram Skills
fontes:
- https://github.com/sergebulaev/instagram-skills
- ../../documentacao/INTEGRACOES.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias: []
projetos: []
testes:
- Descoberta das nove skills em Codex e Claude; parser de URL e modo manual de publish sem credenciais.
limitacoes:
- Publora, Apify e Pixfaro sem teste real
- Instruções em inglês; qualidade em português não avaliada
- Heurísticas de algoritmo são do autor, não verificadas
agente_responsavel: claude
---

# Instagram Skills

Pacote de terceiros (MIT, 1.0.36) para a etapa de distribuição, após a exportação. Instalação, credenciais e limites ficam na [ficha canônica](../../documentacao/INTEGRACOES.md).

Percurso para um Reel: `ig-hook-extractor` (referência) → `ig-caption-writer` → `ig-hashtag-strategist` → `ig-humanizer` em modo audit → postagem manual. Publicar exige autorização explícita do usuário.

Conexões: [[FERRAMENTAS]] · [[workflows/PRODUCAO]] · [[publicidade/CLAIMS-E-CONTINUIDADE]] · [[HOME]].
