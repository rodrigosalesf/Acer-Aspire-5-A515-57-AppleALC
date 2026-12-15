# Critérios de aceitação

| Classe | Teste | Critério |
|---|---|---|
| Estrutura | rc3.py, rc4.py, check_combo_jack.py | layout 58, LineIn sem DSP, IdleTimeout 5000, paths, controles, mapa 256 e periféricos |
| Regressão | rc5.py em cópia | rejeitar por ausência de captura, sem substituir recurso real |
| Integridade | hashes e plutil | Platforms58 e PinConfigs idênticos à RC2 após patch, layout final estável após build |
| Unidade | tests/rc7.cpp | oito threads independentes, IDs, modos, falha, transição assíncrona e retorno direto |
| Integração simulada | tests/replay_wake.py | corpo C++ real extraído, IOKit e elegibilidade simulados, contagem de chamadas, erro e novo sleep |
| Parser | tests/rc7_report_test.py | dados sintéticos, domínio, contagem, C6 inválido e soma entre CPUs |
| Replay | rc7_report.py | reprocessamento local, sem enviar dados do usuário |
| Empacotamento | CI Intel | dois Mach-O x86_64, argumento presente, plist, UUID, teste ZIP e comparação byte a byte |
| Físico | USB de teste | todos os cenários abaixo pendentes |

## Sequência no Acer

- Partida a frio sem plug e com cada plug, reinicialização, desligamento e PT-BR. Conferir voz central, estéreo, volume, ausência de clipping, ruído, chiado e estalo.
- Alto-falantes, TRS, TRRS CTIA, microfone externo e DMIC testados separadamente. Conferir troca automática e repetição rápida. Verificar entrada publicada, selecionada e gravando.
- Gravar e reproduzir simultaneamente, parar em ordens inversas, conferir que o fluxo restante continua. Suspender em reprodução e captura. Trocar plug durante suspensão e na retomada.
- No modo 3 observar adiamento seguido de replay na primeira ativação elegível. Comparar com modo 2. Confirmar tempo até o primeiro som e retorno imediato da gravação. Reprovar qualquer regressão. Não forçar timeouts no kernel.
- Executar protocolo energético após validação funcional. Sem os ensaios não há aprovação de uso diário.

Para reproduzir localmente o teste de callback, aplicar rc7/wake.patch sobre a AppleALC fixada e executar `python3 tests/replay_wake.py /caminho/AppleALC/kern_alc.cpp`. O teste de concorrência é da função pura e não garante serialização do hardware.
