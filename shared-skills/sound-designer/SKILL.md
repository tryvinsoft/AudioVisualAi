---
name: sound-designer
description: "Cria o mapa de eventos sonoros, seleciona ou produz sons licenciados e monta camadas sincronizadas; use para Foley, SFX, ambiência e mixagem de uma produção."
---

Leia storyboard, ações visuais e áudio existente; consultar técnicas anteriores no Vault. Liste o que realmente precisa soar: contato de pés, objeto, porta, interface, respiração, transição, música e ambiência. Cada cue tem ID, frame, intenção, fonte e duração; um efeito genérico não deve preencher todas as ações.

Busque primeiro na biblioteca autorizada. Openverse retorna metadata, não concede direitos sobre tudo; confirmar licença/atribuição na origem. Earshot/Real SFX são alternativas apenas quando instaladas e testadas; Real SFX trabalha com gravações, Earshot tem geração/análise de escopos distintos. Registre o que foi gerado, selecionado ou apenas planejado.

Cadastre assets de áudio e use eventos narration/dialogue/music/sfx/foley/ambience na timeline. O renderer atual aceita gain_db e source_in_frame; ducking, EQ, compressão e espacialização exigem pré-processamento ou adaptador próprio, sem inserir params ignorados. Preserve stems, cortes e originais.

Gere preview com impacto no mesmo frame da ação, examine início audível, caudas, clipping, níveis e fala encoberta. Use probe/qc para métricas e audição quando houver suporte; não afirmar ter ouvido por ter analisado números. Sinais sintéticos do fixture validam sincronização, não sound design profissional. Corrija por trecho, documente limites e encaminhe à quality-control antes da exportação.
