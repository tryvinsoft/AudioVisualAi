# Global Graph e Local Graph

Há duas formas utilizáveis de explorar os mesmos links do Vault: Graph View nativo do Obsidian e os artefatos HTML offline gerados pela CLI. Markdown continua sendo a fonte de verdade. Os grafos não inferem relações semânticas e não implementam RAG.

## Abrir agora

- [Global Graph interativo](grafos/global.html): 33 notas e 154 links no snapshot atual.
- [Local Graph de geometria/luz](grafos/local-product-geometry-light-depth-1.html): sete notas e 22 links no recorte de profundidade um.
- [Global JSON](grafos/global.json) e [Local JSON](grafos/local-product-geometry-light-depth-1.json): derivados para inspeção ou integração.

Abrir os HTML no navegador, sem servidor ou CDN. Há busca por título/ID/tag, filtros por categoria/status, alternância global/local, escolha de nota/profundidade, zoom no ponteiro, arraste, rótulos e painel de links de saída/backlinks. Selecionar uma nota mostra Markdown e link para abri-la no Obsidian. A profundidade percorre links em ambas as direções; setas e backlinks preservam o sentido original.

O HTML contém o snapshot completo do Vault para trocar de centro sem rede. O JSON local contém o recorte solicitado; suas listas de backlinks/saídas conservam referências a notas além do recorte. Links Markdown são relativos ao HTML; links `obsidian://` usam o caminho da máquina que gerou o arquivo. Depois de mover o checkout ou editar notas, regenerar os derivados.

## Regenerar pela CLI compartilhada

```bash
.venv/bin/python studio.py graph-global
.venv/bin/python studio.py graph-local product-geometry-light --depth 1
.venv/bin/python studio.py graph-local product-animation/GEOMETRIA-E-LUZ.md --depth 2 --output-dir /tmp/studio-graphs
```

Os comandos usam `conhecimento/` por padrão; `--vault PATH` aceita outro Vault com o mesmo contrato. `FOCUS` aceita ID estável ou arquivo relativo ao Vault. Profundidade zero mostra só a nota central; limite operacional oito. Templates, arquivos externos, symlinks e relações inferidas ficam fora do grafo de notas. Corrigir `knowledge-check` antes de exportar um Vault inválido.

Os nomes são `global.html/json` ou `local-ID-depth-N.html/json`. Arquivos existentes são preservados; usar `--overwrite` explicitamente para regenerar derivados. Notas e layouts pessoais do Obsidian não são alterados. O módulo também funciona com `.venv/bin/python -m core.studio.graphs graph-global`.

## Uso nativo no Obsidian

Abrir o Vault `conhecimento/`. No Command Palette, executar **Graph view: Open graph view** para o global. Abrir uma nota, como `HOME.md` ou `product-animation/GEOMETRIA-E-LUZ.md`, e executar **Open local graph** para a vizinhança. Ajustar **Depth** no painel de filtros; habilitar backlinks e links de saída para a mesma interpretação de vizinhança da CLI. [Graph View oficial](https://help.obsidian.md/Plugins/Graph+view).

O plugin `graph` já está em `conhecimento/.obsidian/core-plugins.json`. A implementação não escreveu `workspace.json`, `graph.json`, perfis ou configuração pessoal do Vault na raiz. Zoom, forças e painéis pertencem à preferência do usuário. Para comparar o nativo à CLI, filtrar templates com `-path:templates`, manter só arquivos existentes e desabilitar anexos/tags como nós. O app pode incluir os onze templates sem esse filtro; isso explica 43 notas no teste nativo e 32 notas operacionais na CLI.

Grupos de cor, rótulos, forças e distância podem ser ajustados pela engrenagem do Graph View. Proximidade/tamanho gráfico não certificam validação técnica ou causalidade.

## Evidência

Seis testes em `testes/test_graphs.py` cobrem links/backlinks, deduplicação, exclusão de templates, profundidades zero/um/dois, foco por ID/arquivo, rejeição de escape/symlink, proteção contra sobrescrita e escape HTML. JavaScript passou em `node --check`.

Chrome headless com perfil temporário conferiu 32 nós/149 arestas, filtros de categoria/texto, local com sete nós/22 arestas, profundidade zero, seleção, links, backlinks e rótulos; sem exceção de runtime. [Resultado](grafos/browser-test.json), [preview global](grafos/global-preview.png), [preview local](grafos/local-preview.png). Os previews foram inspecionados visualmente.

Obsidian AppImage **1.15.1** também foi executado em perfil isolado com cópia temporária do Vault. Views `graph`, `localgraph` com HOME/profundidade um, `canvas` e `bases` foram abertas, preservando Vault/layout pessoais. [Resultado nativo](obsidian-native-test.json), [Graph nativo](obsidian-graph.png), [Local Graph nativo](obsidian-localgraph.png).

Limites: o grafo retrata links no snapshot; não avalia veracidade, qualidade artística, descoberta de skills ou vantagem de RAG. Corpus maior pode exigir outros filtros/layouts; os testes cobrem 32 notas, não desempenho com milhares de documentos.
