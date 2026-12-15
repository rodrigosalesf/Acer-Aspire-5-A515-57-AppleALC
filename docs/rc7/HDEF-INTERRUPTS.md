# HDEF e DSP

O vetor HDEF do powermetrics agrega eventos. Para cada bloco o analisador soma linhas HDEF entre CPUs e informa quantos intervalos não exibiram o vetor. A média com ausentes zerados é condicional. Não há base para separar IOC de DMA, respostas RIRB a comandos CORB, unsolicited, erro, jack ou wake pelo vetor. Os contadores do driver são de transição e replay, sem acesso ao ISR.

O corte exploratório de 500 eventos por segundo não é critério de aprovação. Nenhum mascaramento ou descarte de IRQ. Cruzar contadores de atividade e de clientes do DSP com os eventos de uso do DMIC e o retorno da suspensão. Não houve alteração no driver digital.
