# Acer Aspire 5 A515-57 — AppleALC

![Acer Aspire 5 A515-57 — Realtek ALC256, Layout 58 e RC4](banner.png)

[🇺🇸 English](README.md) · [Resultados dos testes](TESTS.md) · [Licença](LICENSE.txt)

![Acer](https://img.shields.io/badge/Acer-A515--57-83b81a)
![Codec](https://img.shields.io/badge/Realtek-ALC256-blue)
![Layout](https://img.shields.io/badge/layout--id-58-blue)
![RC4](https://img.shields.io/badge/RC4-tested-green)
![License](https://img.shields.io/badge/license-BSD--3--Clause-lightgrey)

Contribuição não oficial para a comunidade Hackintosh, desenvolvida especificamente para o Acer Aspire 5 A515-57. O objetivo é melhorar o áudio analógico, o Combo Jack P2 e a eficiência energética em repouso.

## Notebook testado

| Componente | Configuração testada |
| --- | --- |
| Notebook | Acer Aspire 5 A515-57 |
| CPU | Intel Core i5-12450H (Alder Lake) |
| Codec | Realtek ALC256 (10EC:0256, rev. 0x100002) |
| Controlador / subsistema | 8086:51C8 / 1025:1616 |
| macOS | Tahoe 26.7.3 (25G342), Intel |
| Bootloader | OpenCore |
| Layout personalizado | 58 (Data: 3A000000) |

## Funcionalidades

- Alto-falantes internos e controle de volume.
- Combo Jack P2: funcionamento relatado pelo mantenedor nas revisões RC3 e RC4.
- Microfone digital interno com a kext independente [TGLDmic-Enhanced](https://github.com/rodrigosalesf/TGLDmic-Enhanced).
- Layout 58 derivado do layout 56 do ALC256: separação da rota digital, remoção do DSP herdado da entrada analógica e inclusão de IdleTimeout=5000 na RC4.

RC4 testada em um notebook e instalada na EFI interna. Outras configurações, versões do macOS, áudio HDMI, suspensão e todos os modelos de headset não foram qualificados.

## Projeto complementar — TGLDmic-Enhanced

[![TGLDmic-Enhanced](https://img.shields.io/badge/TGLDmic--Enhanced-v1.0.0-238636)](https://github.com/rodrigosalesf/TGLDmic-Enhanced/releases/tag/v1.0.0)

Para o microfone digital interno deste Acer, desenvolvemos também o **[TGLDmic-Enhanced](https://github.com/rodrigosalesf/TGLDmic-Enhanced)**, projeto independente composto por uma kext e um plug-in CoreAudio HAL para Intel Smart Sound Technology (SST), com Sound Open Firmware (SOF).

| Projeto | Responsabilidade |
| --- | --- |
| AppleALC Layout 58 (este repositório) | Alto-falantes, saída de fone e rota analógica do Combo Jack |
| TGLDmic-Enhanced | Captura do microfone digital interno pelo Intel SST |

O projeto complementar oferece captura estéreo de 48 kHz, Siri manual e Ditado na configuração de referência. A ativação por voz "E aí, Siri" não está validada. A documentação da versão v1.0.0 do TGLDmic registra a validação original com layout 56; a coexistência com layout 58 foi observada posteriormente neste notebook. Não se trata de uma dependência obrigatória para usar apenas as saídas analógicas.

**[Baixar TGLDmic-Enhanced v1.0.0](https://github.com/rodrigosalesf/TGLDmic-Enhanced/releases/tag/v1.0.0)** · [Guia de instalação](https://github.com/rodrigosalesf/TGLDmic-Enhanced/blob/main/docs/INSTALL-ACER.md) · [Documentação em português](https://github.com/rodrigosalesf/TGLDmic-Enhanced/blob/main/README.pt-BR.md)

## Download e instalação

**[Baixar RC4 testada](https://github.com/rodrigosalesf/Acer-Aspire-5-A515-57-AppleALC/actions/runs/48584149046/artifacts/16423673444)** (artefato temporário do GitHub Actions; pode exigir login). Extraia o pacote, confira o ZIP interno com SHA256.txt e extraia AppleALC.kext.

1. Faça backup da EFI e mantenha uma mídia de recuperação.
2. Substitua AppleALC.kext em EFI/OC/Kexts. Mantenha uma única entrada habilitada em Kernel/Add e a Lilu compatível carregada antes dela.
3. Configure DeviceProperties/Add/PciRoot(0x0)/Pci(0x1f,0x3)/layout-id (Data) como 3A000000. Remova alcid= conflitante e, se utilizar alc-layout-id, mantenha o mesmo valor. Confirme o caminho PCI do equipamento.
4. Teste pela EFI externa antes de migrar à interna. Verifique alto-falantes, headset, microfone e volume.
5. Confira com `kmutil showloaded | grep -i AppleALC` e `ioreg -lw0 | grep '"alc-layout-id"'`. Valor esperado: 3a000000. A versão interna permanece 1.9.9, sem identificar a revisão RC.

Atenção: Tahoe exige suporte apropriado ao AppleHDA, removido na DP2 segundo o projeto original. Não distribuímos kexts proprietárias da Apple, EFI completa ou binários TGLDmic. Consulte a [Wiki oficial](https://github.com/acidanthera/AppleALC/wiki). O patch sozinho não restaura AppleHDA.

## Economia energética observada

| Battery discharge / Descarga (180 s) | RC3 | RC4 |
| --- | ---: | ---: |
| Mean / Média | 14.705 W | 14.339 W |
| Median / Mediana | 14.092 W | 13.915 W |
| Minimum / Mínimo | 13.771 W | 13.795 W |
| Maximum / Máximo | 18.707 W | 16.062 W |

Redução média observada: 2,49%. Uma comparação, tensões diferentes e apenas quatro leituras distintas por teste. Não comprova economia causal ou repetível. A meta de 12–13 W não foi atingida. Consulte [TESTS.md](TESTS.md) para medições do package Intel, CI e limitações.

## Compilação

Conjunto de patches sobre o AppleALC original, não um driver independente. O [workflow RC4](.github/workflows/build-rc4.yml) utiliza revisões fixas de AppleALC, Lilu e MacKernelSDK, aplica RC2 → RC3 → RC4, valida os recursos e compila x86_64 com Xcode no macOS. A RC4 adiciona somente IdleTimeout=5000, propriedade existente em outros layouts; seu efeito em execução não foi comprovado isoladamente.

## Créditos e contribuição

Projeto original: [Acidanthera / AppleALC](https://github.com/acidanthera/AppleALC), vit9696 (desenvolvedor original), toleda, Mirone e autores de layouts, Andrey1970AppleLife e vandroiy2013 (base de codecs) e [todos os colaboradores originais](https://github.com/acidanthera/AppleALC#credits). Dependências: [Lilu](https://github.com/acidanthera/Lilu), [MacKernelSDK](https://github.com/acidanthera/MacKernelSDK), [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg).

Adaptação e testes no Acer: [rodrigosalesf](https://github.com/rodrigosalesf). Licença BSD-3-Clause original preservada em [LICENSE.txt](LICENSE.txt). Projeto independente, sem endosso da Acer, Apple ou Acidanthera. Relatos e contribuições são bem-vindos; remova números de série, UUIDs, MACs e credenciais. Nenhuma nova revisão RC planejada.
