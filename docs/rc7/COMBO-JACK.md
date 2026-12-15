# Combo Jack

O [commit 8ba27b90095a4c7fcc878dd013969cd6b100cea7](https://github.com/torvalds/linux/commit/8ba27b90095a4c7fcc878dd013969cd6b100cea7) descreve perda de conteúdo central com fones já conectados no A515-57G. A tabela Linux associa a placa a ALC256_FIXUP_ACER_COLDBOOT. O código aguarda 500 ms e refaz a classificação se houver conexão inicial fora de S3/S4. A família Realtek diferencia microfone, fone e tipos CTIA/OMTP por detecção própria. A referência justifica um ensaio, sem evidência de que a falha ocorreu no macOS. Não foi inserida espera no kernel.

A RC7 preserva 9 → 34 → 25, 20 → 2 e 33 → 3, mapa 256, HeadsetMic_dBV, MuteGPIO, CommonPeripheralDSP e pin verbs. Hipótese a conferir pelo codec# do Acer em Linux, em hexadecimal, ADC 09, seletor/mixer 22, entrada 19, saídas 14 e 21, DACs 02 e 03. Confirmar tipo, conexões, Power states, Amp caps, Pin-ctls, EAPD e Unsolicited. A leitura do dump pode acordar o codec. Capturá-lo depois das medições.

Entrada publicada, padrão selecionado e gravação efetiva exigem verificações separadas. Em partida a frio com TRS e depois TRRS CTIA, reproduzir voz central e canais isolados antes e depois de reconectar. Verificar no medidor e numa gravação se a fonte é o headset, com o DMIC em teste separado. Repetir com o plug alterado durante suspensão. Interromper ao primeiro atraso, corte, ruído ou perda de detecção.
