# Evolução da recuperação de conhecimento

Estado em 7 de dezembro de 2026: etapas 1 e 2 **em piloto**. Ingestão, índice local, BM25, busca vetorial, busca híbrida e avaliação estão implementados. A busca padrão é híbrida, com `embeddinggemma:300m` no Ollama local, e volta ao BM25 se o modelo faltar. Reranking, Graph RAG e multimodal continuam **planejados**. Este documento não autoriza downloads de modelos ou serviços pagos.

## Piloto textual

O usuário decidiu começar antes dos sinais de necessidade previstos abaixo, para não acumular uma base difícil de migrar.

```bash
python3 -m studio rag-search "pergunta em linguagem comum" --limit 5
python3 -m studio rag-search "voz" --source projeto
ollama pull embeddinggemma:300m   # uma vez por máquina, 622 MB, com autorização
python3 -m studio rag-index
python3 -m studio rag-status
python3 -m studio rag-eval --model embeddinggemma:300m
```

- **Fontes:** notas do Vault, `shared-skills/*/SKILL.md`, registros de `biblioteca/`, Markdown de `documentacao/` e `workflows/`, e PROJECT, DECISIONS e STORYBOARD das produções. Ficam de fora `biblioteca/vozes/`, pacotes de terceiros, templates e projetos `demo-*`. Uma nota nova que siga [METADADOS](../conhecimento/METADADOS.md) entra sozinha, inclusive com propriedades extras. Nota com YAML inválido não entra e gera aviso. Na biblioteca, cada registro JSON com `id` e `nome` vira um documento, como `catalogo.json#transicao-iris`; números e cores ficam só no arquivo original.
- **Índice:** SQLite com FTS5 em `conhecimento/.knowledge/rag.sqlite`, fora do Git. Cada busca confere os arquivos e reprocessa só o que mudou. `rag-index --rebuild` reconstrói tudo.
- **Trechos:** seções por título, com até cerca de 1.400 caracteres, sem quebrar parágrafo, código ou tabela. O YAML vira um trecho próprio. Cada resultado traz arquivo, linhas, estado, fontes, limitações e notas ligadas.
- **Embeddings:** Ollama somente em loopback. Vetores são identificados por conteúdo, digest do modelo e formato de entrada. Sem Ollama ou modelo, a busca padrão volta ao BM25 e avisa.
- **Filtros:** estado, categoria e fonte valem antes do ranking. Notas desatualizadas só aparecem com `--outdated` ou `--status desatualizado`.

Foram escolhidos SQLite e Python próprio porque não acrescentam dependências nem serviço. Qdrant, Chroma, LanceDB e FAISS não foram testados. Reavaliar se a latência incomodar.

### Medição e escolha do modelo

São 56 consultas em `testes/rag_eval.json`, 54 com resposta esperada, escritas pelo agente antes de medir. **Não são consultas reais do usuário.** Medição de 2026-12-07 em todas as fontes, com 184 documentos e 509 trechos:

| Busca | Certo em 1º | Certo entre os 5 |
|---|---|---|
| BM25 | 17/54 | 29/54 |
| Vetorial `qwen3-embedding:0.6b` | 26/54 | 39/54 |
| Híbrida `qwen3-embedding:0.6b`, peso 10 | 25/54 | 40/54 |
| Vetorial `bge-m3` | 22/54 | 41/54 |
| Híbrida `bge-m3`, peso 10 | 24/54 | 39/54 |
| Vetorial `embeddinggemma:300m` | 25/54 | 43/54 |
| **Híbrida `embeddinggemma:300m`, peso 10** | 25/54 | **45/54** |

O critério, definido antes do download, pedia pelo menos quatro acertos a mais que BM25 entre os cinco primeiros, sem piorar o grupo `reserva`, em até 1 s. Modelo e peso foram escolhidos no grupo `ajuste`, onde `embeddinggemma:300m` fez 23/27. No `reserva`, fez 22/27 contra 13/27 do BM25. Uma repetição após atualizar a documentação deu 45/54, contra 30/54 do BM25. A consulta leva cerca de 0,12 s com o modelo carregado na RTX 3050, sem contar a conferência de arquivos, e alguns segundos quando ele precisa carregar. Não houve medição só em CPU.

**A primeira conclusão mudou com o crescimento da base.** Com 96 documentos, a fusão com pesos iguais favorecia `bge-m3`, com 37/42. Depois que a biblioteca de estilos e efeitos entrou, essa configuração caiu para 35/54, abaixo do vetor isolado. Por isso a comparação deve ser repetida a cada crescimento relevante.

Só no Vault, com 33 consultas, `knowledge-search` acertou 19 entre os cinco, BM25 20 e o vetor `embeddinggemma:300m` 26.

`embeddinggemma` segue os Gemma Terms of Use, que têm restrições de uso próprias; não é MIT nem Apache. `bge-m3`, MIT, é a alternativa. O modelo lê até 2.048 tokens por trecho; blocos maiores são truncados no vetor, mas continuam inteiros no BM25.

Em notas sintéticas, com vetores aleatórios de 1.024 dimensões, 10 mil trechos ocuparam 64 MB. A busca BM25 com conferência de arquivos levou 38 ms; a híbrida sem ela, 274 ms, sem contar o embedding da consulta. Isso mede escala, não qualidade.

**Limites:** a busca vetorial sempre devolve os trechos mais próximos, mesmo quando a base não tem a resposta; o agente precisa conferir se o trecho responde. Consultas reais que falharem devem entrar em `rag_eval.json`. Trocar modelo, trechos ou ranking exige nova comparação.

## Fonte de verdade e etapa atual

`conhecimento/` é o Obsidian Vault compartilhado pelos dois agentes e pelo usuário. O Git versiona as notas. HOME.md e os índices oferecem navegação humana; `knowledge-search` recupera trechos e referências para o agente. Skills organizam procedimentos reutilizáveis, e os arquivos de continuidade e timeline.json continuam sendo a representação operacional das produções. Canvas complementa o planejamento visual.

A busca anterior continua disponível. Use na raiz:

```bash
python3 -m studio knowledge-search "iluminação produto" --limit 5
python3 -m studio knowledge-search "motion" --status validado --category motion-graphics --limit 3
python3 -m studio knowledge-check
python3 -m studio knowledge-maturity
```

O comando de maturidade imprime o relatório. `--output CAMINHO` solicita salvamento explícito. A busca não grava consultas por padrão; `--record` permite registrar métricas locais de avaliação, com hash da consulta em vez de seu texto bruto. Não há tarefa externa, cron, serviço de indexação ou automação agendada nesta fase.

## Contrato das notas e do índice futuro

O contrato de `conhecimento/METADADOS.md` inclui ID estável e único, título, tipo, categoria, descrição, tags, ferramentas, fontes, criação, revisão, versão, estado, dependências, projetos, testes, limitações e agente responsável. Use as chaves YAML desse contrato, inclusive `titulo`, `criado_em` e `ultima_revisao`. Templates em `conhecimento/templates/` apoiam documentação consistente; não representam descobertas ou experimentos concluídos.

Separe `planejado`, `experimental`, `testado`, `validado` e `desatualizado`. Estado validado requer evidência para um escopo, versão e ambiente; uma nota desatualizada não vira recomendação porque obteve alta similaridade. Mantenha fatos, hipóteses, resultados e limitações identificáveis, com links ao procedimento e aos recursos originais. Evite duplicação; atualize a nota canônica ou registre por que duas técnicas são diferentes.

Todo índice futuro será derivado e reconstruível. Cada trecho deve manter ID da nota, caminho relativo, título/seção, linhas ou posições, hash do conteúdo, versão, estado, categoria, fontes e vínculos. Alterações em validação ou licença precisam chegar aos resultados sem depender de regenerar o texto da resposta do agente. Remover uma nota deve remover seus trechos e entradas em cache; mudanças de modelo, dimensão ou normalização exigem migração ou reconstrução versionada.

## Reavaliação de maturidade

Ao fechar cada fase importante e sempre que houver crescimento significativo ou novos relatos de recuperação difícil, execute `knowledge-check` e `knowledge-maturity`, examine consultas reais e registre a decisão neste documento e no roadmap. A atividade permanece pendente e recorrente dentro do trabalho do estúdio; não depende de um novo pedido do usuário e não implica agendamento externo.

Avalie volume e diversidade junto com problemas demonstráveis. Mais de 100 documentos relevantes é uma referência para abrir a análise, não uma exigência rígida nem motivo suficiente para instalar RAG. Considere dificuldade de encontrar técnicas específicas, informação dispersa, repetição de pesquisas, erros já documentados, reimplementação evitável e necessidade de relacionar várias técnicas numa produção. Registre exemplos com tarefa, consulta, nota esperada e consequência.

O relatório local distingue indicadores observados de desconhecidos. Hashes repetidos indicam consultas repetidas, não comprovam repetição de erros ou duplicação de soluções. Contagem de palavras e de termos da consulta não mede tokens enviados ao modelo. Um projeto na etapa `export` também não comprova, por si só, aprovação e conclusão audiovisual.

| Indicador | Método e limite |
|---|---|
| Notas, bytes, palavras, estados e categorias | Inventário local; separar templates, índices e notas de conteúdo e informar notas excluídas por metadados inválidos |
| Experimentos validados | Metadados e evidências referenciadas; a existência de uma lista `testes` não prova execução |
| Projetos concluídos | Conferir manifest, aprovação e artefatos/QC; etapa declarada deve aparecer separadamente |
| Frequência, buscas sem resultado e repetição | Somente registros optados por `--record`; ausência de log é dado desconhecido |
| Dificuldade de localizar informação | Relato e consulta com resultado esperado; não inferir automaticamente de zero resultados |
| Tokens recuperados ou gastos | Instrumentação real do cliente/tokenizador em avaliação futura; atualmente desconhecidos |
| Erros repetidos e soluções duplicadas | Inspeção de casos e decisões; similaridade de texto não é prova |
| Recuperação semântica e benefício do RAG | Comparação futura; ainda não medidos |

Snapshot observado em 7 de dezembro de 2026, executando `knowledge-check` e `knowledge-maturity` sobre o vault e os cinco projetos presentes no checkout:

| Indicador atual | Resultado observado |
|---|---|
| Integridade | 32 notas, 1 Canvas, 149 links internos; nenhum erro de verificação |
| Documentos relevantes para a heurística | 29; classificação do módulo, não avaliação humana de relevância |
| Volume textual | 69.431 bytes e 5.697 palavras; não são contagens de tokens |
| Diversidade | 10 categorias presentes |
| Estado das notas | 29 experimentais, 3 testadas; nenhuma validada |
| Experimentos validados | 0; o experimento testado não foi promovido automaticamente a validado |
| Projetos inspecionados | 5; nenhum na etapa export e nenhum com evidência técnica atual de conclusão |
| Uso registrado no vault real | 0 consultas registradas; frequência e latência de uso real desconhecidas |
| Tokens, dificuldade, pesquisa repetida, soluções duplicadas e recall semântico | Desconhecidos; não instrumentados ou avaliados |
| Recomendação local | `continue_textual`; `rag_implemented: false`; nenhum sinal de necessidade identificado pelo relatório |

A ausência de consultas registradas não significa ausência de consultas executadas. Os testes de logging foram feitos numa cópia temporária para não contaminar os indicadores reais. Este snapshot não mede economia de tokens, ganho semântico, custo de RAG ou qualidade artística. Reexecute os comandos após mudanças na base; o relatório salvo explicitamente pelo estúdio fica em `documentacao/knowledge-maturity.json` quando solicitado.

## Evolução planejada

| Etapa | Experimento e resultado necessário para avançar |
|---|---|
| 0 — Markdown e texto | Corrigir notas e links, testar consultas representativas e estabelecer a busca textual como baseline reproduzível |
| 1 — Preparar avaliação | Conjunto rotulado de tarefas, evidências de dificuldade, orçamento e critérios de aceitação antes de escolher stack |
| 2 — RAG textual piloto | Comparar BM25, embeddings e busca híbrida, com filtros, fontes e índice reconstruível num subconjunto local |
| 3 — Melhorar somente com ganho | Testar reranking, expansão de contexto e cache com ablações; manter apenas componentes que melhorem resultados |
| 4 — Relações e Graph RAG | Comparar recuperação por links e múltiplos saltos com a melhor busca híbrida em consultas que exijam conexões |
| 5 — Multimodal | Após validar texto, testar frames, imagens, transcrições e outros recursos em conjunto rotulado próprio |

O ciclo permanece receber tarefa → buscar → verificar → reutilizar/testar → registrar resultado → conectar conhecimento. Até existir um índice, atualizar Markdown e links disponibiliza a descoberta aos dois agentes sem sincronização proprietária.

## Arquitetura do piloto futuro

1. **Ingestão:** ler somente notas e recursos autorizados; validar YAML, IDs, estado e vínculos; produzir manifesto com hashes. Processar somente mudanças e exclusões. Obsidian e Git permanecem a interface e a fonte.
2. **Chunking:** segmentar por títulos e unidades úteis; manter comandos com contexto, tabelas e parâmetros juntos. Experimentar tamanhos e pequena sobreposição, sem fixá-los como receita. Herde os metadados e preserve relações com nota e seção originais. Um trecho não deve separar um resultado da limitação que o qualifica.
3. **Representações:** comparar BM25 para termos, comandos e IDs com embeddings para paráfrases e relações em português. Registrar modelo, revisão, dimensão, normalização e requisitos de prefixo do modelo escolhido. No piloto, `embeddinggemma:300m` superou os outros dois candidatos na comparação acima.
4. **Recuperação híbrida:** aplicar filtros por estado, categoria, ferramenta e permissões ao conjunto candidato. Comparar rankings lexical, vetorial e combinados. Fusão por ranking é um experimento possível para sinais em escalas diferentes, descrito na [documentação de busca híbrida do Qdrant](https://qdrant.tech/documentation/hybrid-queries/); usar esse exemplo não seleciona Qdrant como backend.
5. **Reranking e expansão:** comparar reordenação de poucos candidatos com seu custo. Expandir somente seções vizinhas ou notas relacionadas necessárias, evitando carregar o vault inteiro. Retornar trechos, fonte, estado e limites dentro de um orçamento explícito de contexto.
6. **Índice e cache:** armazenamento local derivado, reconstrução testada, invalidação por conteúdo e política de filtros. Cache deve incluir revisão do corpus, modelo e filtros na chave; uma resposta antiga não deve ressuscitar conhecimento removido ou desatualizado.
7. **Acesso comum:** conservar CLI e contrato de resultados. Avaliar API local ou MCP somente se reduzirem atrito demonstrado para os dois agentes. Desabilitar o piloto deve devolver a busca textual sem quebrar produções.

## Candidatos para comparação futura

Fontes oficiais consultadas em 7 de dezembro de 2026 identificam os projetos. A avaliação deve ser repetida no momento da implementação para versões, licença, requisitos e manutenção. Nenhum candidato está instalado ou aprovado por esta estratégia.

| Camada | Candidatos | Perguntas do experimento |
|---|---|---|
| Índice e busca | [Qdrant](https://qdrant.tech/documentation/), [Chroma](https://docs.trychroma.com/docs/overview/introduction), [LanceDB Embedded](https://docs.lancedb.com/enterprise/v1-16-1/basics/lancedb-embedded) | Uso local, filtros, atualização/exclusão, recuperação híbrida, reconstrução e custo operacional |
| Similaridade ou infraestrutura existente | [FAISS](https://github.com/facebookresearch/faiss), [PostgreSQL/pgvector](https://github.com/pgvector/pgvector) | Quanto código ou serviço adicional será necessário para metadados, texto, persistência e concorrência? |
| Embeddings | [BGE](https://huggingface.co/BAAI/bge-m3), [multilingual-e5](https://huggingface.co/intfloat/multilingual-e5-large), [Nomic Embed](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) e modelos multilíngues disponíveis na época | Qualidade no vocabulário audiovisual em português, tamanho, latência em CPU, memória, licença e necessidade de código remoto |
| Pipeline | [LlamaIndex](https://docs.llamaindex.ai/), [LangChain](https://docs.langchain.com/), [Haystack](https://docs.haystack.deepset.ai/docs/intro) ou Python próprio | Integração, observabilidade, reprodutibilidade e manutenção justificam as dependências extras? |
| Interface dos agentes | CLI compartilhada, scripts, API local ou MCP | Qual alternativa mantém o mesmo estado e resultado para Codex e Claude com menor custo operacional? |

Não selecione por popularidade, número de documentos ou benchmark externo isolado. O host inicial possui pouca RAM/disco e driver NVIDIA indisponível; medir novamente com `doctor` antes de propor modelos locais. Licença de framework, modelo e conteúdo são avaliações distintas. Não é possível estimar custo, latência ou economia de tokens com confiabilidade antes de fixar corpus, ambiente e carga de consultas.

## Plano de avaliação e decisão

Monte um conjunto pequeno de consultas reais em português, com algumas variações de terminologia e casos sem resposta. Inclua: recuperar comando exato; encontrar erro conhecido; relacionar modelagem/PBR/luz/câmera para produto; distinguir experimento de técnica validada; identificar fonte e crédito do prompt; recuperar limitações de ferramenta. Rotule notas e trechos relevantes, exigências de status e resultado esperado. Separe exemplos de ajuste e exemplos reservados para avaliação.

Compare nas mesmas consultas e orçamento: baseline textual atual, BM25, vetor isolado, híbrido e híbrido com reranking. Meça Precision@k, Recall@k, MRR ou nDCG conforme os rótulos, consultas cobertas, falsos positivos e correção das fontes/filtros. Uma nota desatualizada excluída por filtro não conta como erro de relevância apenas por conter palavras semelhantes.

Registre latência p50/p95, tempo de indexação e atualização, RAM, disco, tokens de trechos efetivamente fornecidos ao agente, custo monetário real quando houver e tempo para concluir a tarefa. Economia de tokens e qualidade da produção exigem medição com tarefas equivalentes; não deduza ambas de um índice menor. Verifique ainda citações, recuperação após alteração/exclusão, reconstrução, ausência de resultados e retorno à busca textual.

Antes de rodar o piloto, defina com o projeto critérios de ganho relevante e limites de recurso/latência. Não adote números arbitrários como qualidade já demonstrada. Adote o mecanismo somente se superar o baseline nos problemas que motivaram o experimento, sem violar filtros e rastreabilidade, e se seu custo couber no ambiente. Documente resultados negativos; desabilitar componentes sem ganho é um resultado válido.

## Graph RAG e multimodal

Primeiro use as relações explícitas do vault: links internos, `dependencias`, ferramentas, projetos, experimentos e erros/soluções. Um futuro grafo deve distinguir relação documentada de inferência e conservar a evidência. Teste questões que realmente exijam múltiplas conexões; compare a recuperação por grafo com a busca híbrida e expansão simples por links antes de adicionar Graph RAG.

Após a validação do RAG textual, proponha uma avaliação multimodal separada. Frames precisam de origem, timestamp e direitos; transcrições precisam de idioma e marcação temporal; áudio pode ter descrições e espectrogramas; modelos 3D podem ter metadados e previews. Embeddings visuais ou sonoros não comprovam precisão factual, licenças ou compreensão de eventos. Meça recuperação por modalidade e mista, evitando que múltiplos frames quase iguais dominem os resultados.

## Decisões, experimentos e próximos passos

- Decisão inicial: manter Markdown, Obsidian, Git, YAML e busca textual como infraestrutura atual; preparar metadados e avaliação sem implementar RAG.
- Experimentos de RAG realizados: busca textual, BM25, vetorial e híbrida com três modelos, e teste de escala com dados sintéticos. Reranking, Graph RAG e multimodal não foram testados.
- Teste da etapa textual: busca e filtros retornaram trechos e links; numa cópia temporária, ausência de gravação por padrão, registro optado com hash e salvamento explícito do relatório foram verificados. O vault real passou no teste de integridade. Esses resultados validam o procedimento local, sem demonstrar vantagem de RAG.
- Decisão do snapshot inicial: continuar com recuperação textual. Substituída no mesmo dia pela decisão do usuário de iniciar o piloto.
- Próximo passo: acrescentar consultas reais à avaliação e, com elas, testar expansão pelos links do Vault, primeiro experimento da etapa de grafo.
- Após cada reavaliação, registrar data, escopo, versão do corpus, métricas observadas, desconhecidos, decisão e próximo marco. Persistir somente o relatório solicitado; nenhum agendamento externo é criado.
