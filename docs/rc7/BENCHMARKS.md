# Protocolo A/B

Medir separadamente o modelo Intel, RAPL e descarga da bateria. Conferir leituras impossíveis de residência antes de avaliar resultados.

## Execução local

Usar Python 3 de confiança e diretório local privado. Os registros podem conter dados pessoais e não devem ser publicados. Não executar como administrador uma cópia modificável por terceiros. O coletor grava um diretório novo. O primeiro comando reprocessa dados existentes sem sudo.

```bash
python3 scripts/rc7_report.py amostra.txt pasta-de-coleta
sudo python3 scripts/rc7_capture.py A1 300 "RC6 bateria 50% brilho FullHD wifi on BT off repouso"
python3 scripts/rc7_report.py A1
python3 scripts/rc7_report.py model_W A1 A2 A3 -- B1 B2 B3
python3 scripts/rc7_report.py battery_W A1 A2 A3 -- B1 B2 B3
```

Executar a captura individualmente, alternando A1 B1 B2 A2 A3 B3. Usar RC6 como A e RC7 modo 1 como B após qualificar eventos com 2 e 3. Adicionar controle RC7 modo 0. Manter mesma condição térmica, tela, rede, carga de aplicativos e bateria sem carregador. Estabilizar antes de cada série, manter o mesmo atraso entre wake e início. Separar repouso sem suspensão, wake sem reprodução, wake seguido de reprodução, gravação e duplex. Uma aplicação que já abriu a engine elimina a janela de adiamento. Conferir Kexts.txt contra o UUID da CI e verificar events.txt no intervalo exato. A janela do log inclui até 20 minutos anteriores.

No Ubuntu, executar o mesmo coletor com turbostat instalado e usar RAPL_W entre séries Linux. Conferir pci.txt, beforelinux.txt e afterlinux.txt para vínculo SOF ou HDA, IRQ, runtime PM e energia bruta. Verificar errors.txt e command.json. O acesso a codec# e alsa-info local ocorre depois da amostragem. PowerTOP pode ser usado separadamente para diagnóstico, sem auto-tune. A captura de bateria a cada 5 s usa corrente e tensão ou power_now. Séries sem descarga consistente são descartadas. Não comparar diretamente RAPL e modelo Intel sem verificar o domínio. Não somar Energy Impact.

A comparação resume as médias por repetição, delta B menos A, percentual sobre A e dispersão. Exige três entradas distintas por grupo e contagem uniforme. P95 pelo posto superior. Controlar manualmente as condições e conferir a duração. Só discutir 5,2 W, 4,5–5,0 W, 4,0–4,5 W ou 3 W depois de ensaios reproduzíveis.
