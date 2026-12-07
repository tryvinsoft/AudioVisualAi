# Vault de conhecimento compartilhado

O Vault é a pasta `conhecimento/`. Markdown, YAML e Git continuam sendo a fonte de verdade para usuário, Codex e Claude Code. Não há banco por agente. O pipeline, skills, arquivos de produção e timeline JSON permanecem nos diretórios atuais; notas do Vault apontam para esses documentos em vez de duplicá-los.

## Disponibilidade e abertura

Em 2026-12-07, `obsidian` não aparece no PATH, mas está disponível como **AppImage executável de132MB em `/home/thxssio/AppImages/obsidian.appimage`**. A versão **1.15.1** foi confirmada executando o app em perfil isolado com cópia temporária do Vault. Graph, Local Graph, Canvas e Bases foram abertos sem alterar o layout pessoal. Nenhuma instalação adicional ou plugin comunitário foi necessário. [Evidência nativa](obsidian-native-test.json).

Abrir o aplicativo pelo atalho existente; escolher **Open folder as vault → Open** e selecionar `/home/thxssio/AudioVisualAi/conhecimento`. Abrir `HOME.md`; o Vault já inclui `.obsidian/`, notas conectadas, onze templates, uma base de catálogo e um Canvas. Não abrir a raiz inteira do repositório como outro Vault para duplicar índices. [Instruções oficiais de Vault](https://help.obsidian.md/vault), [pasta de configuração](https://help.obsidian.md/configuration-folder).

## Organização e contrato

`HOME.md` indexa todas as categorias solicitadas, indicando conteúdo existente ou planejado. Categorias sem caso real não geram diretórios vazios. `METADADOS.md` define campos/tipos, IDs únicos e critérios de promoção. Os cinco estudos técnicos anteriores foram preservados e receberam propriedades/conexões; dezesseis fichas de ferramentas e quatro notas de prompts são pontes para fontes canônicas.

O YAML mantém `id`, `titulo`, `tipo`, `categoria`, `descricao`, `tags`, `ferramentas`, `fontes`, `criado_em`, `ultima_revisao`, `versao`, `status`, `dependencias`, `projetos`, `testes`, `limitacoes` e `agente_responsavel`. Datas são strings ISO entre aspas e listas contêm strings, para manter um contrato simples entre interfaces e scripts. Propriedades aninhadas não são necessárias; detalhes de execução ficam no corpo/JSON. [Properties oficial](https://help.obsidian.md/Editing+and+formatting/Properties).

`planejado`, `experimental`, `testado`, `validado` e `desatualizado` descrevem o conhecimento no escopo indicado. Consulta documental não comprova integração; gerar arquivo não comprova qualidade. Uma nota validada aponta para comando, versões, entrada, resultado e limitações. Templates são sempre planejados e ficam fora do inventário/busca/métricas de maturidade.

## Uso pelos agentes

Na raiz do repositório:

```bash
.venv/bin/python studio.py knowledge-search "materiais PBR" --limit 5
.venv/bin/python studio.py knowledge-search "motion" --category motion-graphics --status validado
.venv/bin/python studio.py knowledge-check
.venv/bin/python studio.py knowledge-maturity
```

Ler os trechos relevantes, conferir fontes/status e localizar implementações existentes antes de produzir. Depois de uma etapa, registrar parâmetros/resultados na produção e atualizar conhecimento reutilizável, em vez de copiar o histórico da conversa. `--record` na busca registra consulta local opcional para métricas; frequência, dificuldade e tokens não medidos devem continuar desconhecidos. Reavaliar maturidade após crescimento significativo ou conclusão de fase. Zero resultados sob filtro `validado` é uma lacuna legítima.

No Obsidian, inserir um dos onze arquivos de `templates/` com **Templates: Insert template**. O ID `preencher-id-unico`, autor, descrição, categoria e fontes precisam ser substituídos; inserir um template não realiza testes. Variáveis de título/data ficam entre aspas. `templates.json` aponta para `templates`, sem executar scripts. [Templates nativo](https://help.obsidian.md/Plugins/Templates).

## Recursos nativos

| Recurso | Configuração concreta | Escopo de verificação |
| --- | --- | --- |
| Graph View e backlinks | Links internos reais entre índices, ferramentas, prompts, técnicas e workflows | Global e Local nativos abertos em perfil isolado; HTML offline também testado |
| Properties | Frontmatter plano consistente e filtros de status/categoria | Parser/validador da CLI; editor GUI não testado |
| Canvas | `conhecimento/canvas/producao.canvas` conecta notas reais de arte, referência, câmera, movimento e produção | JSON/IDs/arestas/caminhos verificados; view nativa aberta no Obsidian1.15.1 |
| Bases | `conhecimento/catalogo.base` lista notas e possui vista de validados | YAML/filtros revisados; view nativa aberta no Obsidian1.15.1 |
| Templates | Onze modelos para os tipos solicitados | Sem testes fictícios ou plugins adicionais |

Graph visualiza relações formadas pelos links; não é busca semântica nem RAG. [Graph View](https://help.obsidian.md/Plugins/Graph+view). Canvas usa o formato aberto JSON Canvas; seus nós de arquivo apontam para dentro do Vault e a timeline externa aparece como anotação textual. O diagrama complementa planejamento e não executa produção/aprovação. [Canvas](https://help.obsidian.md/Plugins/Canvas), [spec JSON Canvas 1.0](https://jsoncanvas.org/spec/1.0/).

Bases mantém dados nos Markdown/propriedades e descreve vistas em `.base`. A base criada filtra Markdown fora de templates e permite comparar status/revisão; ela é uma visão derivada, não outro banco de conhecimento. [Bases](https://help.obsidian.md/bases), [sintaxe](https://help.obsidian.md/bases/syntax).

`.obsidian/app.json` fica no padrão mínimo; `core-plugins.json` contém apenas recursos nativos, `templates.json` configura a pasta e `community-plugins.json` está vazio. Não há credencial, Sync/Publish contratado, workspace de usuário ou cache versionado. A configuração foi preparada como texto; a GUI ainda pode ajustá-la conforme a versão do aplicativo.

## Plugins comunitários avaliados

Nenhum foi instalado. A documentação oficial explica que plugins herdam o acesso do aplicativo e podem ler arquivos/conectar à internet; modo restrito é o padrão para impedir execução de terceiros. Avaliar código, versão, necessidade e compatibilidade antes de eventual instalação. [Segurança de plugins](https://help.obsidian.md/Extending+Obsidian/Plugin+security).

| Plugin e fonte original | Utilidade | Decisão atual |
| --- | --- | --- |
| [Dataview](https://github.com/blacksmithgu/obsidian-dataview) | Consultas avançadas sobre notas; variante JS executa código | Adiado: Bases + busca CLI resolvem o inventário inicial |
| [Templater](https://github.com/SilentVoid13/Templater) | Templates dinâmicos e automações com código | Adiado: Templates nativo satisfaz os onze modelos sem execução adicional |
| [Excalidraw](https://github.com/zsviczian/obsidian-excalidraw-plugin) | Desenho livre/diagramas além dos cards do Canvas | Adiado até haver storyboard que exija desenho livre e revisão do plugin |
| [Obsidian Git](https://github.com/Vinzent03/obsidian-git) | Interface Git e automação de commit/sync | Adiado: CLI Git já é fonte de verdade; automação não deve concorrer com gravações dos agentes |

Não ativar auto-commit, auto-push, comandos de sistema de templates ou plugins JS por conveniência sem necessidade concreta. A decisão decorre do escopo atual, não de proibição permanente; registrar uma avaliação nova se o ganho se tornar demonstrável.

## Limites e evolução

O Vault permanece utilizável por arquivos e CLI sem executar Obsidian. A sessão nativa isolada validou abertura de Graph/Local/Canvas/Bases; não certifica toda preferência pessoal, uso mobile ou plugins comunitários. Custos/licenças/versões das ferramentas audiovisuais continuam em `INTEGRACOES.md` e no manifesto correspondente.

RAG, embeddings, busca híbrida, índices vetoriais, multimodal e Graph RAG estão apenas na [estratégia de evolução](RAG_STRATEGY.md). Avaliar melhoria real sobre a pesquisa textual com métricas antes de implementar; um índice futuro será reconstruível a partir do Git. A quantidade de documentos isolada não autoriza nem justifica a implementação.

## Validação observada

Em 2026-12-07, `knowledge-check` terminou com `valid:true`, **32 notas**, **149 links**, **1 Canvas** e nenhum erro. Foram conferidos separadamente os quatro JSON de configuração, YAML de `catalogo.base`, onze templates planejados sem testes fictícios, datas como strings e oito nós/sete arestas do Canvas com arquivos internos existentes.

A busca `materiais PBR` retornou primeiro a nota `product-geometry-light`, com trechos e conexões pertinentes; filtragem por `validado` pode retornar zero, pois não há notas promovidas a esse estado. `knowledge-maturity` observou 29 notas experimentais e três notas testadas (FFmpeg, Openverse e experimento de timeline), sem projeto final completo e sem telemetria de consulta registrada; recomendou continuar com busca textual. Esses números são um snapshot reproduzível pelos comandos acima e mudarão com o conteúdo. A GUI foi validada em perfil isolado; plugins comunitários, Blender, serviços de voz e RAG não foram executados.


Global e Local Graph utilizáveis, links de artefatos, comandos CLI, configuração nativa e limites estão em [GRAFOS.md](GRAFOS.md).
