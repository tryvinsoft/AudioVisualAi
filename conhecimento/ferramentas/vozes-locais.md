---
id: tool-vozes-locais
titulo: Vozes locais - Chatterbox e VoiceStudio
tipo: ferramenta
categoria: ferramentas
descricao: Narração e clonagem de voz sem tarifa, no próprio computador
tags:
- ferramentas
ferramentas:
- Chatterbox
- VoiceStudio
fontes:
- https://huggingface.co/ResembleAI/Chatterbox-Multilingual-pt-br
- https://github.com/resemble-ai/chatterbox
- https://github.com/VoiceStudio-Labs/VoiceStudio
- https://huggingface.co/k2-fsa/OmniVoice
- https://huggingface.co/openbmb/VoxCPM2
- ../../documentacao/INTEGRACOES.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: planejado
dependencias: []
projetos: []
testes:
- Licenças e contratos lidos nas fontes em 2026-12-07.
- Cliente e servidor testados com voz simulada; nenhum modelo instalado ou ouvido.
limitacoes:
- qualidade em português brasileiro não ouvida
- memória de vídeo e tempo por fala não medidos
- pesos OmniVoice, padrão do VoiceStudio, são CC-BY-NC e não servem para uso comercial
- conta original do VoiceStudio fora do ar em 2026-12-07; confirmar o espelho antes de instalar
agente_responsavel: claude
---

# Vozes locais: Chatterbox e VoiceStudio

Duas alternativas gratuitas à Fish Audio e à ElevenLabs, guardadas para o outro computador do usuário. Instalação, comandos, licenças e o que falta testar ficam na [ficha canônica de integrações](../../documentacao/INTEGRACOES.md).

- **Chatterbox pt-BR:** primeira opção a testar. Feito para português do Brasil, com clonagem e licença MIT.
- **VoiceStudio:** aplicativo com vários motores. Para marca ou cliente, usar `voxcpm2`, nunca `omnivoice`.

Clonagem só com autorização do titular da voz, com as amostras fora do Git.

Conexões: [[ferramentas/fish-audio]] · [[ferramentas/elevenlabs]] · [[HOME]].
