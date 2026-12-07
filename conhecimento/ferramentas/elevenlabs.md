---
id: tool-elevenlabs
titulo: ElevenLabs
tipo: ferramenta
categoria: ferramentas
descricao: TTS, STT, alinhamento e SFX complementares
tags:
- ferramentas
ferramentas:
- ElevenLabs
fontes:
- https://elevenlabs.io/docs/api-reference/text-to-speech/convert
- ../../documentacao/INTEGRACOES.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias: []
projetos: []
testes:
- Consulta documental oficial e inventário do manifesto.
- Comandos voice-* testados com rede simulada em 2026-12-07. Chave, saldo e vozes consultados de verdade; síntese não testada.
limitacoes:
- Mario - Excited sem ID confirmado
- sem chamada real testada
agente_responsavel: codex
---

# ElevenLabs

TTS, STT, alinhamento e SFX complementares. Esta nota é uma ponte de navegação do Vault; requisitos, instalação, comandos/API, custos, licenças, alternativas e testes ficam na [ficha canônica de integrações](../../documentacao/INTEGRACOES.md) e no [manifesto executável/inventário](../../ferramentas/manifest.json). Corrigir a ficha canônica antes de atualizar esta síntese, evitando manuais divergentes.

Estado observado: Comandos `voice-status`, `voice-list`, `voice-estimate` e `voice-generate` implementados; síntese real pendente de chave e autorização. Versão/release documental: `Versão/revisão ainda não fixada no ambiente.`. Limitações relevantes: Mario - Excited sem ID confirmado; sem chamada real testada.

Antes de usar: ler a ficha, consultar `doctor`, verificar versão/licença, insumos autorizados e orçamento quando houver API. Registrar comando real, artefato e QC no projeto. A presença desta nota não certifica integração.

Fonte oficial: [ElevenLabs](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).

Conexões: [[ferramentas/fish-audio]] · [[publicidade/CLAIMS-E-CONTINUIDADE]] · [[HOME]].
