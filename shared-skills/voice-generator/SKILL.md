---
name: voice-generator
description: "Planeja e gera voz autorizada para narração ou diálogo usando serviços/adaptadores disponíveis; use para escolher voz, ritmo, emoção e registrar custo e proveniência."
---

Leia roteiro, storyboard e perfis de voz existentes. Se a fala soar como texto lido, volte à skill storytelling antes de gerar; não corrija gírias e hesitações para a norma escrita. Defina idioma, pronúncia, intenção, ritmo e emoção por trecho. Para clonagem, usar apenas voz/amostras autorizadas e guardá-las fora do Git; os adaptadores atuais não implementam upload/clonagem.

Consulte as fichas Fish Audio/ElevenLabs no Vault e core/studio/adapters/README.md. Planeje payload sem credencial com `python3 -m studio tts-plan --provider fish --text TEXTO --voice-id ID_REAL` ou provider elevenlabs. Não presumir ID da voz Mario - Excited; disponibilidade pertence à conta.

Para um roteiro em lista JSON, siga esta ordem: `voice-status` (chave e saldo), `voice-list` (vozes), `voice-estimate` (custo). Apresente voz, texto e valor ao usuário e só depois da autorização execute `voice-generate` com `--max-usd` igual ao teto autorizado e `--allow-paid`. Use `--env-file .env`; nunca peça a chave na conversa nem abra o `.env`. Não escolha vozes que imitem pessoas reais ou personagens sem direito comprovado; na Fish, parta de `voice-list --licensed`. Para chamar atenção, use texto, ritmo e interpretação ligados à cena; um tipo original só serve quando combina com a história.

Vozes locais sem tarifa: `--provider chatterbox` (pesos MIT) e `--provider voicestudio`, com o servidor já instalado e ativo; veja a seção de vozes locais em documentacao/INTEGRACOES.md. Não instalar nem baixar pesos sem autorização. No VoiceStudio, `omnivoice` é só para uso não comercial; para marca ou cliente, use `voxcpm2`.

Antes de uma chamada paga, calcular estimativa com o modelo/unidade atuais e verificar autorização explícita de custo e conteúdo. A função synthesize exige allow_paid=True como declaração do caller, não substitui approvals.json nem concede aprovação. Chaves vêm do ambiente e nunca são incluídas em logs/payloads de documentação. Não repetir chamadas faturáveis automaticamente para corrigir estética.

Gere trechos curtos com nomes claros, registre provedor/modelo/voz/texto, meça duração com probe e examine clipping, pausas e inteligibilidade. Cadastre o arquivo como asset com origem/licença e posicione narração/diálogo na timeline. Ajuste animação à voz medida. Um mock HTTP ou arquivo criado não comprova naturalidade: registrar análise objetiva, audição real quando disponível e revisão pendente quando não. Preserve stems e atualize o handoff.
