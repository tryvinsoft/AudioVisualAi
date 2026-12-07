---
name: color-grading
description: "Planeja e aplica correções de cor e look coerentes entre planos preservando originais; use na pós-produção quando houver mídia e referências de cor reais."
---

Leia intenção visual, mídia original, metadados de cor e destino. Faça probe antes de tratar gamma, primárias, faixa limitada/completa e transferência; não assumir que toda fonte é SDR BT.709. Preserve masters, perfis e arquivos originais.

Separe correção técnica do look criativo. Equalize exposição, balanço e continuidade de planos, depois ajuste contraste/saturação/curvas de forma motivada pela direção de arte. LUTs precisam de licença, espaço de entrada/saída e teste; aplicar uma LUT desconhecida não comprova transformação correta.

Use filtros realmente disponíveis no FFmpeg ou ferramenta de cor validada; documente o comando/revisão, parâmetros e formato intermediário. O renderer atual não possui um evento color-grading genérico: pré-processe cópia e cadastre-a como novo asset, ou implemente adaptador antes de inserir parâmetros. Não sobrescrever origem.

Compare frames representativos e scopes/medidas disponíveis antes/depois, procurando clipping, pele/produto alterado, banding, ruído e salto de plano. Metadados corretos não certificam aparência; registre monitor/percepção e limitações de revisão. Teste um trecho curto e encode de distribuição antes de render longo; integrar clip corrigido à timeline, reavaliar QC e manter receita editável no projeto/Vault.
