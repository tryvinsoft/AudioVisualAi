# Central de Materiais — Fernando DS

Autor: **Fernando DS**. Fonte: <https://fernandods.com.br/centraldeMateriais/>. Consulta em 2026-12-07.

Os textos e os prompts pertencem ao autor e não foram copiados para este repositório. Não encontramos declaração de licença nas páginas extraídas; por isso aqui ficam só o estudo em palavras próprias, os links e os hashes do HTML consultado. Para o texto original, abra a página.

| Página | Assunto | SHA-256 do HTML |
|---|---|---|
| [Central](https://fernandods.com.br/centraldeMateriais/) | Índice | `33607330530e…` |
| [motion/](https://fernandods.com.br/centraldeMateriais/motion/) | Folha de estilo para tutorial falado | `ace5a207504b…` |
| [estilos/](https://fernandods.com.br/centraldeMateriais/estilos/) | Coleção de efeitos de edição | `cc6b25593df5…` |
| [efeitos/](https://fernandods.com.br/centraldeMateriais/efeitos/) | Seis efeitos detalhados | `ceabdb24938d…` |
| [viral/](https://fernandods.com.br/centraldeMateriais/viral/) | Pesquisa de vídeos acima da média e roteiro | `afaecfba48c4…` |
| [narrativas/](https://fernandods.com.br/centraldeMateriais/narrativas/) | Ideias extraídas da própria fala | `fd2131673f6f…` |

## O que entendemos e o que fizemos

| Princípio estudado | Aplicação no estúdio |
|---|---|
| O estilo é um conjunto de regras escrito antes da edição | 18 folhas em `biblioteca/folhas-de-estilo/`, com schema e ajustes por produção |
| O objeto citado aparece na tela, com a aparência real | Edição semântica em `core/studio/semantic.py` |
| Cada inserção acompanha a fala e sai com a ideia | Âncoras na transcrição, uma inserção por vez |
| Só pausas longas saem, com folga; vale a última tomada repetida | `core/studio/cutting.py`, com limites definidos por folha |
| Uma cor de destaque reservada | Identidade com um único `destaque` |
| Rosto livre, medido em mais de um momento | Componentes longe do rosto por padrão; conferência de frames na skill. Detecção automática não implementada |
| Números só de fonte real | Regra nas skills e na lista de qualidade das folhas |
| Comparar o vídeo com a média do próprio canal | Workflow de Reels e `viral-research` |
| Uma ideia por roteiro; o vídeo entrega o que promete | Campos `gancho`, `narrativa` e `cta` das folhas |
| Partir da própria fala para achar teses e ganchos | Nota de retenção no Vault; sem comando próprio |

## Efeitos

Os efeitos inspirados no autor foram escritos do zero em Python e trazem `inspirado_em` na ficha (`effect-show ID`). A lista e as diferenças estão em [BIBLIOTECA](../../conhecimento/efeitos-visuais/BIBLIOTECA.md). Ainda sem equivalente: relógio, feed, camadas e rabisco.

Os clipes demonstrativos foram vistos em folhas de contato só para estudo e não estão no repositório. Eles não têm áudio, então nada aqui descreve o som usado pelo autor. O clipe geral da página de estilos não foi examinado.
