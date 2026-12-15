# AppleALC Layout 58 RC7 experimental

**CI_VERIFIED** para a compilação Intel. **HARDWARE_PENDING** para áudio, economia, estabilidade e validação de callbacks no Tahoe. Não promover para uso diário até completar [a matriz](TEST-MATRIX.md). O comportamento experimental vem desligado.

[CI 3](https://github.com/rodrigosalesf/Acer-Aspire-5-A515-57-AppleALC/actions/runs/49618542204) · [Artefato com os dois ZIPs](https://github.com/rodrigosalesf/Acer-Aspire-5-A515-57-AppleALC/actions/runs/49618542204/artifacts/16918142294) · [Instalação e recuperação](KNOWN-LIMITATIONS.md) · [Política e modos](POWER-MANAGEMENT.md) · [38 objetivos](ROADMAP.md) · [Benchmark](BENCHMARKS.md)

## Auditoria de 15 de dezembro de 2026

- Base RC6 compilada em 3f4912e, com histórico preservado até 8f8fa06. Contrato b4f47a9, implementação 885ae29, CI bba522f, proteção do timer e ensaios 7876766, matriz af9b313. Fonte da build c7e94137a129d5b17c6eae16336e641d63b6ab85.
- Xcode 26.6, macos-26-intel, dependências da RC6 fixadas e conferidas. Lilu Debug, AppleALC Debug e Release aprovadas. Validação de plist e x86_64, argumento alcrc7 no executável, integridade ZIP e comparação do executável extraído.
- Aprovados o contrato do Combo Jack, a rejeição da fixture RC5, a política C++ com oito threads, o callback real com dependências simuladas e dois testes sintéticos do analisador. Clang Analyzer executado no teste da política, sem cobertura integral do kernel. Coletores validados sintaticamente, sem ensaio pareado em Ubuntu/macOS.
- As execuções 49615365417 e 49616652762 pararam após Debug por alteração do XML pelo ResourceConverter/generate.sh. A CI 3 verifica a árvore plist tipada completa e a versão descomprimida do recurso presente no Mach-O. A serialização compactada do layout muda entre configurações e o SHA256 canônico permanece 797aa16b63fa6fe5bfeb3b70143df0c36a85f7eb80f81e88ed1198bf972ec243. Platforms58 e PinConfigs passaram também na comparação de bytes com a base pós-patch.
- Avisos herdados incluem três usos de %s com const char ** em DBGLOG de seleção de controlador de kern_alc.cpp na AppleALC fixada, versões antigas de deployment target, ordem manual e scripts sem saídas declaradas. O runner também sinalizou depreciação do Node 20 das Actions v4. Ver arquivos de warnings no artefato. Não foram identificados avisos específicos da nova política.

| Configuração | UUID x86_64 |
|---|---|
| Debug | 868FF6D3-EEB1-3407-BA8F-750F4ABB0202 |
| Release | 5FE40614-0BB4-3CEC-9C35-C5C220E9642D |

## SHA256

```text
934e32e692c2f9a583146a21b1b55b27272c77a2c97d4aec43f26d829d271e96  AppleALC-Layout58-RC7-Debug.zip
3ff5347cbf582f4b703c5aeef131dc08c920505d20efc1416e33dd686f656770  AppleALC-Layout58-RC7-Release.zip
```

O pacote externo do Actions tem SHA256 35771c0169b0e089ef710e5a62cdc9948bae05fb3d0d8205e3a4bd40dfb23300. O GitHub indica expiração em 15 de março de 2027. O arquivo SHA256.txt dentro dele verifica os ZIPs individuais.
