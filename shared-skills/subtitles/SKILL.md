---
name: subtitles
description: "Prepara e revisa legendas com marcações temporais, legibilidade e arquivos SRT/VTT; use após haver fala real ou uma transcrição fornecida."
---

Leia voz/transcrição e storyboard; use o áudio real, não a duração estimada do roteiro. Preserve idioma, nomes, pontuação e sentido. Se houver Whisper validado e checkpoint local confiável, o wrapper whisper_transcribe em adapters/local_tools.py evita download por nome; consulte seu README antes de executar. Serviço pago depende de autorização própria.

Revise a transcrição e divida por unidades legíveis, acompanhando pausas e cortes. Converta marcações para frames uma vez no FPS do projeto; início inclusivo e fim exclusivo. Eventos subtitle suportados usam params.text. Estilos cinéticos ou palavra a palavra precisam de componente implementado, sem adicionar parâmetros que o renderer rejeita.

Garanta contraste, tamanho, área segura e tempo de leitura no destino; não ocultar mãos, produto, rostos ou interface essencial. Para motion complexo, reutilize kinetic-typography com a mesma marca temporal da fala. Não declarar alinhamento perfeito por existir SRT.

Execute validate e render do projeto; o renderer gera sidecars SRT/VTT e reposiciona intervalos em render parcial. Inspecione frames de entrada/saída, caracteres acentuados, ordenação e sobreposição; confirme ouvindo quando houver suporte ou registre revisão auditiva pendente. Preserve a transcrição e as legendas editáveis, confira arquivos separados e integre o QC final.
