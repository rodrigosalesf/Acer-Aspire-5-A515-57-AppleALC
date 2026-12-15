# Matriz de engenharia RC7

A comparação em LINUX-COMPARISON.md precede as decisões abaixo. Cada linha separa a mudança ou limite atual da evidência necessária. IMPLEMENTED refere-se ao código ou teste indicado. Qualificação de CI, riscos e resultados por build constam em STATUS.md e TEST-MATRIX.md. As decisões de manter a RC6 usam 3f4912e como referência. Os identificadores 15–38 organizam os assuntos dos lotes D–G.

| ID | Objetivo | Estado | Evidência e decisão | Ensaio ou dependência | Referência | Commit base da decisão |
|---|---|---|---|---|---|---|
| RC7.01 | InputLowPower | BLOCKED | Sem escrita artificial | Traçar estado elétrico e política do controlador | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 3f4912e |
| RC7.02 | Entrada ociosa | BLOCKED | LineIn mantida. Sem comando seguro de suspensão independente | Comparar publicada, selecionada e gravando | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 3f4912e |
| RC7.03 | ADC 09 | BLOCKED | Rota 9/34/25 preservada. Confirmação elétrica ausente | Dump, captura e leitura de estados | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 3f4912e |
| RC7.04 | D0/D3 | BLOCKED | AFG 3 configurado. Sem forçar transição | Verificar wake e compartilhamento SST | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 3f4912e |
| RC7.05 | Amplificador | HARDWARE_PENDING | Replay de EAPD adiado sob condições específicas | Primeiro som e potência após wake | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 885ae29 + 7876766 |
| RC7.06 | IdleTimeout | HARDWARE_PENDING | 5000 mantido com referência 48/100 | Medir tempo real de idle | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 3f4912e |
| RC7.07 | Widgets | INVESTIGATING | Mapa lógico de sete nós documentado | Confirmar conexões por codec# | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 3f4912e |
| RC7.08 | Detecção | HARDWARE_PENDING | Periféricos preservados | Conectar e remover TRS e TRRS | [COMBO-JACK](COMBO-JACK.md) | 3f4912e |
| RC7.09 | TRS/TRRS | HARDWARE_PENDING | Quirk Acer identificado no Linux. Sem portar coeficientes | Partida fria, voz central, CTIA | [COMBO-JACK](COMBO-JACK.md) | 3f4912e |
| RC7.10 | Microfone sob demanda | HARDWARE_PENDING | Ativação da primeira engine preservada. Sem gating novo | Gravar headset sem DMIC | [COMBO-JACK](COMBO-JACK.md) | 3f4912e |
| RC7.11 | Desconectado | BLOCKED | Falta evento confiável para gating por presença | Verificar sense e wake | [COMBO-JACK](COMBO-JACK.md) | 3f4912e |
| RC7.12 | Mic Bias | BLOCKED | Sem prova do controle de bias no Acer | Dump e retorno imediato | [COMBO-JACK](COMBO-JACK.md) | 3f4912e |
| RC7.13 | Alternância | HARDWARE_PENDING | Saídas e caminhos originais | Testar troca nos dois sentidos | [COMBO-JACK](COMBO-JACK.md) | 3f4912e |
| RC7.14 | Ruído | HARDWARE_PENDING | Sem mute adicional. Replay pode alterar latência | Ouvir primeiro frame e transições | [COMBO-JACK](COMBO-JACK.md) | 3f4912e |
| RC7.15 | Picos IRQ | INVESTIGATING | Ausências distinguidas de zeros | Repetir sem processos concorrentes | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 7876766 |
| RC7.16 | Origem IRQ | BLOCKED | Vetor agregado não identifica IOC, RIRB ou unsolicited | Traço do proprietário | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 3f4912e |
| RC7.17 | Contadores | IMPLEMENTED | Quatro contadores de transição com logs esparsos | Comparar modos 2 e 3 | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 885ae29 + 7876766 |
| RC7.18 | Correlação | IMPLEMENTED | Análise por blocos e wakeups do kernel | Repetir com carga controlada | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 7876766 |
| RC7.19 | Redundância IRQ | BLOCKED | Nenhum evento dispensável isolado | Exigir proveniência antes de filtrar | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 3f4912e |
| RC7.20 | Erros | HARDWARE_PENDING | Retorno e falha de replay registrados em diagnóstico | Simulação passou. Checar no retorno | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 885ae29 + 7876766 |
| RC7.21 | Recursos SST | INVESTIGATING | HDEF compartilhado, sem MMIO adicional | Cruzar estados pré e pós | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 3f4912e |
| RC7.22 | Referências DSP | INVESTIGATING | Verificar PowerHold e clientes | Confirmar após uso repetido | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 3f4912e |
| RC7.23 | Reativações | INVESTIGATING | Sem atribuição causal dos boots do DSP | Correlacionar clientes com boots | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 3f4912e |
| RC7.24 | DMA simultâneo | HARDWARE_PENDING | TGLDmic preservada sem arbitrar DMA | Duplex digital e analógico | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 3f4912e |
| RC7.25 | Independência | HARDWARE_PENDING | Nenhuma rota IntMic extra | Comparar gravações das fontes | [HDEF-INTERRUPTS](HDEF-INTERRUPTS.md) | 3f4912e |
| RC7.26 | Suspensão | HARDWARE_PENDING | Usa pendência por codec já existente | Suspender parado e em fluxo | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 885ae29 + 7876766 |
| RC7.27 | Retorno | HARDWARE_PENDING | Idle adiado e Active imediato em simulação | Validar callbacks Tahoe | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 885ae29 + 7876766 |
| RC7.28 | Jack no wake | HARDWARE_PENDING | Nenhuma alteração de pin sense | Trocar plug durante sleep | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 3f4912e |
| RC7.29 | Recuperação | HARDWARE_PENDING | Falha e retorno assíncrono seguem RC6 | Validar retomada e ausência de loop | [POWER-MANAGEMENT](POWER-MANAGEMENT.md) | 885ae29 + 7876766 |
| RC7.30 | Ciclo completo | HARDWARE_PENDING | PT-BR preservado por configuração externa | Reiniciar, desligar e conferir nomes | [TEST-MATRIX](TEST-MATRIX.md) | 3f4912e |
| RC7.31 | Escopo | IMPLEMENTED | IDs, bytes de wake, layout e sistema restritos | Testes negativos de identidade | [TEST-MATRIX](TEST-MATRIX.md) | 885ae29 + 7876766 |
| RC7.32 | Concorrência | HARDWARE_PENDING | Política pura, contadores atômicos e ciclo original | Oito threads locais. Estressar duplex físico | [TEST-MATRIX](TEST-MATRIX.md) | 885ae29 + 7876766 |
| RC7.33 | Configuração | IMPLEMENTED | Modos 0 a 3 e fallback | Testar seleção pelo boot | [TEST-MATRIX](TEST-MATRIX.md) | 885ae29 + 7876766 |
| RC7.34 | Regressão | CI_VERIFIED | RC5 rejeitada em cópia pelo contrato existente | Testar fones fisicamente | [TEST-MATRIX](TEST-MATRIX.md) | 7876766 |
| RC7.35 | Análise | IMPLEMENTED | Compilação estrita da política e Clang Analyzer | Auditar warnings das dependências | [TEST-MATRIX](TEST-MATRIX.md) | 7876766 |
| RC7.36 | Benchmark | IMPLEMENTED | Coletores e estatísticas separados por domínio | Validar Ubuntu e três séries por grupo | [BENCHMARKS](BENCHMARKS.md) | 7876766 |
| RC7.37 | Pacotes | CI_VERIFIED | Workflow Intel com ZIP, UUID e SHA256 | Conferir STATUS e UUID carregado | [TEST-MATRIX](TEST-MATRIX.md) | 7876766 |
| RC7.38 | Aceitação | HARDWARE_PENDING | Procedimento USB e rollback documentados | Completar matriz física | [TEST-MATRIX](TEST-MATRIX.md) | 7876766 |
