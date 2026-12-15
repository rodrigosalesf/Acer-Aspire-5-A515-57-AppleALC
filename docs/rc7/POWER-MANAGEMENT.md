# Retorno ocioso do ALC256

A RC6 recuperou a topologia da RC4 após a perda dos fones na RC5. A RC3 já havia removido o DSP herdado de LineIn. Nos layouts ALC256 11, 13, 21, 28, 48, 56, 66 e 100 examinados aparecem LineIn e ambas as saídas. Apenas 48 e 100 nessa seleção oferecem a referência IdleTimeout 5000. Nenhum fornece InputLowPower. Não há contrato documentado para usar essa chave como controle de energia do ADC.

## Intervenção

A RC6 substitui ConfigData pela sequência de wake 01 47 0c 02 e guarda BootConfigData. Esse único verbo SET_EAPD_BTLENABLE para NID 0x14 solicita EAPD habilitado. A chamada original da AppleHDA sempre acontece primeiro. No modo experimental, quando já existe reenvio pendente e o retorno Sleep → Idle é síncrono e bem-sucedido, a RC7 mantém alc-sleep-status pendente e evita chamar initializePinConfig naquele instante. O próximo Active consome a pendência pelo código original, inclusive para captura. Novo sleep mantém uma única pendência. Um novo callback Idle fora de Sleep → Idle volta ao caminho original. Não há temporizador próprio, polling, lock novo ou ação futura fora do ciclo de vida do codec.

O teste exige Darwin 25, callbacks existentes da AppleALC, pin ativo, configuração única de quatro bytes, codec, função, layout e PCI da placa. Nenhum símbolo adicional é interceptado. Caminho ausente, assíncrono, erro de transição, configuração diferente e retorno direto para Active mantêm a decisão da RC6. Se o replay falhar, conserva-se o tratamento original com log e limpeza da pendência, sem repetição automática. A sincronização das transições ainda depende do ciclo da IOAudioFamily. A serialização física deve ser verificada.

A economia possível restringe-se ao período posterior ao wake sem áudio. Não há comando de desligamento. Se o firmware ou a AppleHDA já tiver habilitado EAPD, o ganho elétrico pode ser nulo. Não há efeito esperado em repouso contínuo sem transição. A validação exige comparar o primeiro som e o período ocioso após wake em modos 2 e 3.

| Boot-arg | Ação |
|---|---|
| ausente ou alcrc7=0 | decisão da RC6 |
| alcrc7=1 | adiar quando elegível |
| alcrc7=2 | diagnóstico com replay original |
| alcrc7=3 | adiar e diagnosticar |

Apenas os modos 2 e 3 registram AcerRC7. Eventos 0, 1, 2 e 3 significam adiamento, replay bem-sucedido, falha do replay e retorno de transição diferente de sucesso, respectivamente. O último pode incluir confirmação assíncrona. Os contadores são atômicos e registram apenas potências de dois. A última linha é um limite inferior. Sem evento, não presumir ativação. Confirmar a sequência 0 e 1 com o UUID correto antes de ensaiar o modo 1.
