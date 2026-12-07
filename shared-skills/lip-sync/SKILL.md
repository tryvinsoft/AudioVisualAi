---
name: lip-sync
description: "Alinha fala real a fonemas, visemas e expressões de um personagem; use quando uma boca visível deve acompanhar diálogo ou narração atribuída ao personagem."
---

Leia Story Bible, diálogo e recurso facial real do personagem. Gere/registre a voz autorizada antes de finalizar animação dependente; meça áudio e preserve a faixa original. Abertura aleatória da boca não satisfaz lip sync.

Escolha ferramenta de alinhamento disponível e modelo de visemas compatível com idioma e rig. Registre versão, licença, fonte e confiança do alinhamento. Transcrição ou timestamps por palavra não são automaticamente marcações de fonemas; corrigir nomes, pausas e sons importantes antes de mapear.

Mapeie fonemas para poses, mandíbula/lábios, durações e transições, incluindo silêncios e coarticulação quando o motor permitir. Use o FPS do projeto como referência única; voz, visemas, cabeça, olhar, gestos e emoção devem concordar, sem aplicar todas as ações com a mesma curva.

Teste uma frase curta com consoantes/aberturas distintas e um silêncio. Inspecione frames em contatos labiais e ouça quando houver percepção disponível; caso contrário, registre a revisão auditiva pendente. Compare marcas e áudio real, mantendo fonte editável. O backend atual não implementa inferência de fonemas/rig facial completo; estudar rotas de terceiros não prova funcionamento. Só ligar lip-sync à renderização após teste real e aprovação do storyboard, preservando o contrato de timeline.
