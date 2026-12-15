# O que o Linux permite concluir

Conferir localmente a identidade PCI, o codec, a configuração efetiva, as versões e os UUIDs antes de comparar resultados.

| Mecanismo Linux | macOS no Acer | Evidência | Diferença | Adaptação | Risco |
|---|---|---|---|---|---|
| power_save e autosuspend | IdleTimeout 5000 | hda_codec_runtime_suspend, layout 58 | unidades e escopo distintos | preservar temporizador nativo | estalos e latência |
| power_save_controller | estados lógicos do controlador | azx_runtime_suspend, IORegistry | proprietário PCI distinto | só observar | perder jack ou DSP |
| power_save_node | rotas AppleHDA | path_power_update consulta uso conjunto | sem mapa elétrico Darwin | aguardar dump, stream e estado real | cortar caminho compartilhado |
| Eventos unsolicited e jack wake | headphone e microphone publicados | snd_hda_jack_unsol_event, hda_suspend | IRQ comum não identifica fonte | preservar eventos | detecção perdida |
| Referências de atividade | primeira engine ativa, última ociosa | IOAudioDevice::audioEngineStarting/Stopped | callback por dispositivo | adiar apenas replay extra de EAPD | primeiro som |
| SOF, DMA, clocks e gating | TGLDmic e AppleHDAController irmãos | hda-dsp.c e HDEF | propriedade dividida | nenhum acesso a MMIO | concorrência e travamento |
| D0, D3 e alimentação PCI | AFGLowPowerState 3 configurado | PinConfigs e runtime_pm | propriedade não mede D3hot/D3cold | sem escrita | perda de wake |
| Tipo de headset e bias | LineIn e MuteGPIO | alc_determine_headset_type | sem equivalência comprovada dos coeficientes | ensaio TRS e TRRS | ruído, falso positivo |

O driver Linux efetivo do notebook ainda precisa ser identificado por lspci e pelo vínculo em sysfs. O parâmetro de snd_hda_intel isolado não descreve o SOF. Não subtrair uma medição de domínio desconhecido do modelo Intel do macOS.

## Fontes

- [ALC269 e ALC256 no commit Acer](https://github.com/torvalds/linux/blob/8ba27b90095a4c7fcc878dd013969cd6b100cea7/sound/hda/codecs/realtek/alc269.c), [Realtek](https://github.com/torvalds/linux/blob/master/sound/hda/codecs/realtek/realtek.c), [widgets](https://github.com/torvalds/linux/blob/master/sound/hda/codecs/generic.c), [controlador](https://github.com/torvalds/linux/blob/master/sound/hda/controllers/intel.c), [SOF](https://github.com/torvalds/linux/blob/master/sound/soc/sof/intel/hda-dsp.c).
- [Árvore v6.12](https://github.com/torvalds/linux/tree/v6.12/sound/pci/hda) para patch_realtek.c, hda_intel.c, hda_codec.c, hda_generic.c e hda_jack.c. [PM de áudio](https://docs.kernel.org/sound/designs/powersave.html), [runtime PM](https://docs.kernel.org/power/runtime_pm.html), [powercap](https://docs.kernel.org/power/powercap/powercap.html).
- [IOAudioDevice](https://github.com/apple-oss-distributions/IOAudioFamily/blob/main/IOAudioDevice.cpp) como referência de ciclo de vida, sem assumir identidade binária com Tahoe. [AppleALC fixada](https://github.com/acidanthera/AppleALC/blob/ff01db21749271916d44605503499ceaa61d94b2/AppleALC/kern_alc.cpp), [SimpleHDA](https://github.com/laobamac/SimpleHDA) e [TGLDmic](https://github.com/rodrigosalesf/TGLDmic-Enhanced). Implementação independente, sem copiar código Linux.
