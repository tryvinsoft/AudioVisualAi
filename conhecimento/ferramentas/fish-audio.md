---
id: tool-fish-audio
titulo: Fish Audio
tipo: ferramenta
categoria: ferramentas
descricao: TTS expressivo e ASR
tags:
- ferramentas
ferramentas:
- Fish Audio
fontes:
- https://docs.fish.audio/api-reference/endpoint/openapi-v1/text-to-speech
- ../../documentacao/INTEGRACOES.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias: []
projetos: []
testes:
- Consulta documental oficial e inventário do manifesto.
- Busca pública de vozes executada sem chave em 2026-12-07; comandos voice-* testados com rede simulada. Saldo e filtro de vozes licenciadas consultados de verdade com chave. Síntese real de 21 falas em três vozes; audição humana pendente.
limitacoes:
- s3-pro-free debitou o preço do s3-pro no teste de 2026-12-07; tratar como pago
- biblioteca pública inclui nomes de pessoas reais e personagens; exigir direito comprovado
- skills/API apresentam divergência de modelo padrão; enviar model sempre
agente_responsavel: codex
---

# Fish Audio

TTS expressivo e ASR. Esta nota é uma ponte de navegação do Vault; requisitos, instalação, comandos/API, custos, licenças, alternativas e testes ficam na [ficha canônica de integrações](../../documentacao/INTEGRACOES.md) e no [manifesto executável/inventário](../../ferramentas/manifest.json). Corrigir a ficha canônica antes de atualizar esta síntese, evitando manuais divergentes.

Estado observado: Comandos `voice-status`, `voice-list`, `voice-estimate` e `voice-generate` implementados; síntese real testada em 2026-12-07, detalhes na ficha de integrações. Versão/release documental: `Versão/revisão ainda não fixada no ambiente.`. Limitações relevantes: `s3-pro-free` foi cobrado no teste; skills/API apresentam divergência de modelo padrão; enviar model sempre.

Antes de usar: ler a ficha, consultar `doctor`, verificar versão/licença, insumos autorizados e orçamento quando houver API. Registrar comando real, artefato e QC no projeto. A presença desta nota não certifica integração.

Fonte oficial: [Fish Audio](https://docs.fish.audio/api-reference/endpoint/openapi-v1/text-to-speech).

Conexões: [[ferramentas/elevenlabs]] · [[workflows/PRODUCAO]] · [[HOME]].
