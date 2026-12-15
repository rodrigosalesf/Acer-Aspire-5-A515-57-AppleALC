# Limitações e recuperação

Candidata experimental, sem aprovação física. A validação dos símbolos instalados depende da execução dos callbacks existentes no Tahoe com SimpleHDA. O UUID do pacote e os eventos de diagnóstico devem coincidir com o ensaio. Se não coincidirem, não inferir ativação. Não há leitura direta do estado elétrico do ADC, EAPD, bias ou codec nem acesso a CORB/RIRB. A hipótese é reduzir o tempo com amplificador habilitado após wake. Uma queda de consumo em idle comum não foi demonstrada.

## Instalação reversível

1. Conservar a EFI interna e um dispositivo de recuperação com a RC6 já testada. Duplicar a configuração funcional em EFI USB separada. Não modificar proteções do sistema.
2. Extrair o pacote externo e validar com `shasum -a 256 -c SHA256.txt` na pasta dos ZIPs. Extrair somente Release para o ensaio normal. Guardar Debug separada.
3. Substituir apenas EFI/OC/Kexts/AppleALC.kext na cópia de teste. Manter uma única entrada AppleALC ativa em Kernel/Add após Lilu, caminhos existentes, SimpleHDA, TGLDmic, layout 58 e shda-lang=pt_BR. Validar a configuração com o ocvalidate correspondente à versão do OpenCore.
4. Iniciar pela USB sem alcrc7 para o controle. No boot-args da EFI de teste, adicionar apenas um valor alcrc7 por vez conforme POWER-MANAGEMENT.md. Comparar UUID do kmutil showloaded com Release.uuid, ignorando o caminho após o UUID. Sem confirmação, não classificar a build pelo número 1.9.9.
5. Se houver perda de som, falha de retorno, estalo, travamento ou mudança de microfone, inicializar pela EFI RC6 preservada. Retirar o argumento na cópia experimental e restaurar o bundle RC6 integral. Não misturar executável e Info.plist de versões diferentes.

Se a diferença persistir, medir separadamente descarga da tela, residência do pacote e atividade de CPU, iGPU e DC6, runtime de PCIe/NVMe, USB, rede, aplicativos e DSP. Registrar alterações em cada projeto responsável somente após isolar o efeito.
