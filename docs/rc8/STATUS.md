# AppleALC experimental RC8 · ALC256 · layout 58

A candidata investiga se a reentrada do grupo de áudio em baixa energia mantém o controlador ocupado após a suspensão. O objetivo é evitar que as referências do dispositivo cresçam até o limite. A causa ainda precisa de confirmação no Acer. Esta versão não deve substituir a EFI estável antes da comparação física.

## O que mudou

- No Darwin 25, `alcrc8=1` seleciona a política experimental. `alcrc8=0` é o controle na mesma build. Ambos desativam o adiamento da RC7. Sem `alcrc8`, continua valendo o argumento da RC7. Use apenas um argumento por ensaio.
- A intervenção exige o controlador 8086:51c8, subsistema 1025:1616, codec 10ec:0256 revisão 100002, função de áudio 1, layout 58 e configuração de retorno compatível. Se a seleção falhar, o fluxo normal da AppleALC continua. Verifique a ativação em cada inicialização.
- A cópia privada de HDAConfigDefault solicita D0 para AFGLowPowerState. A propriedade PCI de HDEF pode continuar em 03. A RC8 antepõe SET_POWER_STATE D0 ao grupo 01, DACs 02 e 03, ADC 09 e pinos 14, 19 e 21 nos dados de início e retorno. Mantém os 168 bytes originais de início e o EAPD de retorno. O mixer 22 fica fora. Não há acesso direto a registradores, máscara de interrupções, temporizador novo ou alteração da TGLDmic.
- Em ambos os modos, inclusive no caminho genérico de configuração analógica, a RC8 equilibra as referências das duas cópias de dicionário. O array já retém seu conteúdo. O dispositivo IOHDACodecDevice é um objeto distinto. A RC8 nunca tenta baixar artificialmente seu contador.
- O marcador AcerRC8Policy comprova a publicação da configuração. Não comprova que o hardware obedeceu a cada comando. D0 pode aumentar o consumo em repouso ou interferir na reprodução. A configuração é experimental e reversível por reinicialização.

## Evidência técnica externa

A [SimpleHDA examinada](https://github.com/laobamac/SimpleHDA/blob/10e6d091b75ebf37782f84ce82076c13be85e881/Sources/kern_start.cpp) mantém as imagens registradas em memória. Não foi localizada nessa rotina uma retenção do codec a cada interrupção. A correspondência exata com binários de terceiros depende do código usado na compilação. A AppleHDA é proprietária. O fluxo foi investigado pelos pontos de integração da AppleALC.

O [relato da SimpleHDA nº 6](https://github.com/laobamac/SimpleHDA/issues/6) descreve outro codec, ALC289, no mesmo modelo de controlador. D0 reduziu as interrupções, mas houve perda de áudio. É a motivação para preservar as rotas e exigir testes de reprodução e captura. Um [dump de referência de outro ALC256](https://gist.github.com/Nihhaar/505b363ce11e80d23182d2e7f664230f) e os [verbos HDA](https://github.com/torvalds/linux/blob/master/include/sound/hda_verbs.h) orientam a sequência. O [código OSObject do XNU](https://github.com/apple-oss-distributions/xnu/blob/main/libkern/c%2B%2B/OSObject.cpp) documenta o limite 0xfffe. Reinicie entre ensaios para obter uma nova instância.

## Comparação física pendente

1. Preserve a EFI funcional. Use somente uma cópia de teste em USB com a mesma SimpleHDA, TGLDmic e demais extensões. Confira SHA256.txt antes de extrair o ZIP Release. Substitua apenas a AppleALC da cópia. Mantenha o layout 58. Comece com alcrc8=0 sem alcrc7.
2. Compare com alcrc8=1 em nova inicialização. Mantenha fonte de energia, brilho, periféricos e carga de trabalho iguais. Em cada modo, colete uma janela de cinco minutos em repouso antes da suspensão e outra após cada um de três ciclos de suspensão e retorno. Aguarde a estabilização após parar o áudio. Nomeie as janelas na ordem de coleta.
3. Em cada retorno, verifique o primeiro som, ambos os canais dos alto-falantes, volume, mudo, fone TRS, headset TRRS com microfone, retorno ao alto-falante ao desconectar, microfone digital, entrada analógica e gravação durante reprodução. Observe atrasos, silêncio, estalos e cortes. Repita um ciclo com o headset conectado. Se perder áudio, volte à EFI estável.
4. Execute o comando a partir da raiz do repositório com o caminho para o arquivo de UUID extraído do artefato. Use 0 no controle e 1 na candidata.

```sh
python3 scripts/rc8_check.py live 1 /caminho/Release.uuid
```

O script lê o registro e o UUID, usa sudo para powermetrics e salva apenas um JSON resumido na pasta pessoal. Nenhuma mudança na EFI. A coleta não inicia suspensão nem toca som. O modo replay processa gravações antigas, sem validar a ativação.

- Reprovar com qualquer regressão funcional, saturação ou pelo menos cinco amostras consecutivas com HDEF ≥ 1.000/s em repouso. Esse limiar é de triagem local.
- Revisar aumentos de referências entre janelas, mesmo se estiverem estáveis dentro de cada janela. Exigir ausência de crescimento persistente. Os dois extremos podem perder picos transitórios.
- Vetor ausente não equivale a zero. Sem nenhuma leitura do vetor, confirmar com outra fonte. NO_STORM_OBSERVED descreve apenas uma janela, não qualifica a versão. Comparar potência do pacote e residência C2 antes e depois, além da descarga em bateria sob condições equivalentes. Rejeitar aumento sustentado ou inconclusão sobre energia.
- Se o controle não reproduzir a falha, repetir com o comportamento original da RC7 em inicialização separada antes de atribuir uma melhora à RC8.

## Testes locais sem acesso ao codec

```sh
clang++ -std=c++14 -Wall -Wextra -Werror -pthread tests/rc8_policy.cpp -o /tmp/rc8-policy && /tmp/rc8-policy
clang++ -std=c++14 -Wall -Wextra -Werror -fsanitize=address,undefined tests/rc8_registry.cpp -o /tmp/rc8-registry && /tmp/rc8-registry
PYTHONPATH=scripts python3 tests/rc8_check_test.py
```

O teste de registro simula IOKit e falhas individuais de alocação e publicação. Ele não modela o comportamento elétrico do codec nem falhas simultâneas durante a restauração.
