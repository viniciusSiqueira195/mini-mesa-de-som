# Histórico de versões

## 1.4.0 — 2026-11-26

Esta versão traz o novo equalizador estúdio de 5 bandas dedicado para voz, controle de
pré-amplificação com transição suave, suporte completo a predefinições de equalização
personalizadas salvas no disco, filtros passa-alta e passa-baixa integrados, ampliação do
volume do microfone e dos programas de até 200% com aviso modal acessível a partir de 105%,
reconexão automática e recuperação inteligente de fones de ouvido e migração dinâmica para
headsets sem fio (cabo para wireless) sem interromper a transmissão e melhorias gerais de
acessibilidade com leitura de valores em decibéis e porcentagens.

### Reconexão automática e recuperação de fones e retorno de áudio

- **Detecção e recuperação inteligente de retorno**: resolve o problema de congelamento/silêncio
  quando o fone de ouvido é desconectado e reconectado. O motor detecta automaticamente a inatividade
  do dispositivo e restabelece a rota sem interromper a transmissão do microfone no cabo virtual.
- **Suporte dinâmico a fones sem fio (cabo para wireless)**: ao desconectar o cabo e ligar um headset
  sem fio (USB/Bluetooth), a mesa migra automaticamente a rota para o novo dispositivo padrão ativo do
  Windows ou por correspondência de modelo, sem necessidade de desativar e reativar a mesa.
- **Atualização de dispositivos a quente**: o botão "Atualizar dispositivos" (F5) agora permanece
  habilitado mesmo com a mesa em execução, permitindo detectar novos periféricos conectados e alternar
  o retorno em tempo real.
- **Avisos de acessibilidade fidedignos**: quando o retorno é desconectado, o leitor de tela (NVDA)
  é informado imediatamente ("Mesa ativa (Retorno desconectado - aguardando fone...)"), e anuncia o
  restabelecimento assim que o fone volta a tocar.
- **Encerramento seguro e transparente em perda de microfone**: se o microfone físico for desplugado
  inesperadamente durante o uso, a mesa notifica o usuário de forma fidedigna, atualizando o estado
  da interface para evitar falsas indicações de que a transmissão continua ativa.

### Controles de volume até 200% e janela de aviso de saturação

- Controles deslizantes de volume para o microfone e para os programas com ajuste de 0% a 200%,
  permitindo ganho extra tanto na voz quanto nos programas transmitidos.
- Navegação pelo teclado em passos precisos de 5% pelas setas direcionais e 25% pelo Page Up / Page Down.
- Leitura direta em porcentagem nos leitores de tela (ex.: "100 por cento", "105 por cento") em vez de valores brutos.
- Janela modal de aviso acessível disparada automaticamente ao atingir 105% de volume:
  - **Volume dos programas**: alerta que o áudio padrão do computador já opera em 100% e que o aumento excessivo
    pode gerar distorção, saturação (estouro de áudio), estalos, cortes e riscos à audição.
  - **Volume do microfone**: esclarece que o ajuste acima de 100% oferece ganho extra projetado especialmente para
    microfones fracos ou com captação baixa que necessitam de reforço.
- Duas caixas de seleção independentes ("Deixar no volume 100" e "Aumentar o volume ... (estou ciente e salvar no disco)")
  que iniciam desmarcadas por padrão, garantindo que o usuário escolha conscientemente a ação.
- Navegação exclusiva entre as opções pelas setas direcionais, marcação pela barra de espaço e tecla Tab
  para ir diretamente ao botão Confirmar (sem atalhos mnemônicos como Alt+C para leitura mais limpa no NVDA).
- Instrução concisa e direta para leitores de tela: "Setas para navegar, Espaço para marcar, Tab para confirmar."
- Gravação permanente da preferência de ciência no disco (`preferences.json`), liberando o controle até 200%
  em sessões futuras sem reexibir o aviso.

### Equalizador estúdio de 5 bandas e pré-amplificação

- Cinco bandas de frequência paramétricas dedicadas à clareza e presença vocal: Graves e
  Corpo (150 Hz), Clareza / Anti-Lata (450 Hz), Proximidade (1,5 kHz), Articulação e Presença
  (3,2 kHz) e Brilho e Ar (8 kHz), ajustáveis de -16 dB a +16 dB.
- Controle de Pré-amplificação de Ganho (-16 dB a +16 dB) com rampa suave de transição de
  20 ms para evitar cliques ou estalos ao alternar níveis.
- Filtro passa-alta anti-vibração (80 Hz) e filtro passa-baixa anti-chiado suave (12 kHz)
  integrados à seção do equalizador.

### Predefinições de equalização de fábrica e personalizadas

- Predefinições de fábrica prontas para uso: Voz de Estúdio, Microfone Fraco / Clareza,
  Voz Encorpada / Rádio, Voz Suave, Anti-Ruído / Ambiente Ruidoso e Padrão plano (0 dB).
- Suporte a criar, salvar e excluir predefinições personalizadas diretamente na interface,
  com gravação instantânea e permanente no arquivo de preferências do disco.
- Ao selecionar uma predefinição salva, a interface esconde os controles deslizantes para
  uma navegação mais limpa e oferece botão rápido para exclusão. Para editar, basta alternar
  para Personalizado.

### Acessibilidade aprimorada

- Leitores de tela (NVDA, JAWS e Narrador do Windows) agora anunciam os valores em decibéis
  formatados (ex.: "+3 dB", "menos 2 dB", "0 dB") diretamente nas barras deslizantes de equalização
  e valores em porcentagem nas barras deslizantes de volume.

### Presets lúdicos de voz em tempo real

- Integração dos presets **Idosa trêmula** (+1.5 semitons com tremolo suave a 5.2 Hz) e **Idoso rouco** (-1.5 semitons com tremolo suave).
- Processamento em streaming com transição suave, permitindo combinar com redução de ruído, equalizador e reverb.
- Módulo `voice_presets.py` independente e compatibilidade com preferências e rotas salvas anteriormente.

## 1.3.0 — 2026-10-24

Esta versão traz atalhos globais para mutar o microfone e ativar a mesa, mostra o
TeamTalk na lista de programas e reduz os estalos ouvidos ao transmitir pelo cabo
virtual. Ela inclui também as correções da captura de programas, que estavam
previstas para a versão 1.2.8, e o ganho maior do microfone.

### Atalhos globais para mutar e ativar a mesa

- Em Ferramentas, Configurar atalhos globais, há dois atalhos novos e opcionais: um
  para mutar e desmutar o microfone e outro para ativar e desativar a mesa. Cada um
  tem seu modificador e sua tecla, e os dois funcionam com a Mini Mesa minimizada.
- Como a tela não é vista com a janela escondida, os dois respondem com um som,
  mesmo com os sons de aviso desligados.
- A aba Dispositivos ganhou a caixa Mutar microfone, que mostra o estado do mudo e
  vale junto com o atalho. O mudo continua ao mexer no volume ou reativar a mesa e
  é desfeito quando o programa é aberto de novo.
- Dois atalhos com a mesma combinação são recusados com uma mensagem, antes de salvar.

### TeamTalk na lista de programas

- O TeamTalk aparece na lista Programas enviados na transmissão, como os outros
  aplicativos. Os processos do sistema e da própria Mini Mesa continuam fora.
- O texto da lista avisa que o programa que recebe a transmissão como microfone, como
  o TeamTalk ou o Discord ligado ao cabo, não deve ser marcado, senão quem fala com
  você ouve a própria voz de volta.

### Menos estalos no áudio

- O microfone, o cabo virtual e a captura dos programas funcionam cada um no seu
  relógio, e a diferença entre eles fazia a fila de áudio transbordar ou esvaziar, o
  que se ouvia como estalo. Agora, quando a fila sai da faixa ideal, ela é tocada até
  1% mais rápido ou mais devagar, sem descartar blocos nem inserir silêncio. Sem
  diferença de relógio, o áudio passa sem nenhuma alteração.
- A fila da saída aceita seis blocos em vez de quatro, o que absorve um bloco perdido
  ou dobrado do microfone sem descartar áudio.
- O áudio dos programas recebe a mesma compensação. Se ele faltar mesmo assim, some e
  volta com um pequeno desvanecimento, depois de juntar uma reserva, em vez de abrir
  um buraco seco. Um programa parado deixa de contar como falta.
- Uma diferença de relógio maior que cerca de 0,5% ainda pode produzir estalos.

### Estatísticas no diagnóstico

- Ferramentas, Abrir diagnóstico mostra agora as estatísticas do áudio da mesa ativa,
  ou da última ativada: silêncios e blocos descartados no cabo e no retorno, faltas e
  descartes no áudio dos programas, blocos acima do prazo de processamento, avisos do
  microfone e quantas correções de relógio foram feitas.
- Quem ouvir estalos pode copiar o relatório com a mesa ativa, depois de alguns
  minutos de transmissão, e enviá-lo: os números mostram se o problema vem do ritmo
  entre os dispositivos, da captura dos programas ou do processamento.

### Captura de programas

- Ao ativar a mesa, os programas marcados são localizados novamente pelo nome, em vez
  de usar os identificadores guardados quando a lista foi carregada. Uma mesa aberta
  por muito tempo, por exemplo durante uma sessão no TeamTalk, não tenta mais capturar
  processos que já foram encerrados.
- O componente nativo Placasom.exe ignora processos que terminaram e captura os
  demais. A captura só falha quando nenhum dos programas escolhidos está aberto.
- Quando a captura dos programas falha, a mensagem agora diz isso e orienta a
  atualizar a lista, em vez de sugerir que o microfone está ocupado.
- Quando o mesmo dispositivo aparece por mais de uma interface do Windows, a saída
  estéreo é preferida à mono, o que corrige a transmissão em mono que aparecia de vez
  em quando no cabo virtual.
- O noise gate abre e fecha de forma mais suave, sem mudar o momento em que age, para
  a voz soar menos cortada nas gravações com voz e programas.

### Volume do microfone

- O volume do microfone vai de 0% a 100%, com ganho de até quatro vezes, para quem tem
  um microfone fraco. O volume dos programas continua de 0% a 200%.

## 1.2.7 — 2026-09-21

Esta atualização deixa a lista de programas mais simples de usar, especialmente
com navegadores e outros aplicativos que abrem vários processos.

### Programas agrupados na transmissão

- Cada nome de executável aparece uma única vez na lista. Por exemplo, vários
  processos de chrome.exe ficam reunidos em um só item, sem repetir linhas com PIDs.
- Marcar um programa seleciona todos os seus processos encontrados; desmarcá-lo
  retira o grupo da transmissão. Os identificadores continuam sendo usados
  internamente para capturar o áudio, sem poluir a interface.
- A lista mantém os estados marcado e desmarcado para facilitar a leitura com NVDA.
- Ao usar Atualizar programas, a seleção acompanha o nome do aplicativo mesmo
  que seus processos tenham mudado. Se a mesa estiver ativa, a captura é atualizada
  sem precisar desativá-la e reativá-la.
- As seleções antigas por PID são reconhecidas ao abrir a mesa: quando um processo
  salvo ainda está presente, seu grupo aparece marcado.

## 1.2.6 — 2026-09-20

Esta atualização corrige a duplicação e o eco da voz ao ajustar a intensidade
da redução de ruído para valores abaixo de 100%.

### Redução de ruído

- O sinal original agora recebe o mesmo atraso real do áudio tratado pelo
  RNNoise antes da mistura, mantendo as duas rotas sincronizadas.
- A mistura parcial da redução de ruído deixa de produzir voz duplicada ou eco.
- Um novo teste mede o atraso do RNNoise nativo para evitar que o problema volte
  em futuras alterações do processamento de áudio.

## 1.2.5 — 2026-09-14

Esta versão melhora a continuidade do áudio e dá mais controle sobre a limpeza
e os modificadores de voz. Também facilita abrir e esconder a Mini Mesa durante
uma chamada e evita que o programa seja iniciado duas vezes.

### Áudio e limpeza da voz

- A redução de ruído agora possui intensidade ajustável de 0 a 100, permitindo
  equilibrar a remoção de ruído com a naturalidade da voz.
- O modificador de voz ganhou um modo de compatibilidade opcional. Ele usa mais
  margem de áudio para reduzir cortes em computadores e dispositivos que exigem
  maior estabilidade, com o custo de um pequeno aumento no atraso.
- Foram corrigidas rotas que podiam manter duas cópias da voz ao usar a redução
  de ruído.
- Ajustes internos melhoram a continuidade do áudio e reduzem falhas breves na
  reprodução e no retorno local.

### Janela e inicialização

- Em Atalhos globais, agora é possível configurar uma combinação própria para
  mostrar a Mini Mesa sobre os outros programas ou minimizá-la novamente.
- A mesma tela oferece a opção de iniciar a Mini Mesa com o Windows. Ela vem
  desligada por padrão e abre o aplicativo sem ativar a transmissão de áudio.
- Ao abrir a Mini Mesa uma segunda vez, a instância já aberta é mostrada ou
  minimizada, em vez de criar duas mesas que poderiam disputar os dispositivos.
- A restauração da janela pela bandeja e pelo atalho recebeu proteção contra
  acionamentos duplicados.

### Interface

- Os controles de voz, efeitos criativos, reverb e redução de ruído foram
  reorganizados para manter a navegação correta por teclado e leitor de telas.
- A lista de dispositivos de retorno descreve com mais clareza as saídas locais
  compatíveis.

## 1.2.4 — 2026-09-09

A Mini Mesa de Som agora grava suas transmissões em arquivo e permite mudar os
programas transmitidos sem interromper a mesa. Esta versão também melhora a
mistura de vários programas e corrige a repetição de um mesmo efeito sonoro.

### Nova guia Gravar

- Salve suas gravações em WAV, MP3 ou OGG. Na guia Gravar, escolha o formato,
  confira as opções de qualidade e selecione a pasta onde deseja guardar os arquivos.
- São três modos de captura: apenas sua voz com os efeitos aplicados; apenas o
  áudio dos programas marcados para transmissão; ou ambos, voz e programas juntos.
  A seleção de programas determina quais aplicativos entram na gravação: não é
  uma captura geral de todos os sons do computador.
- O nome do arquivo é opcional. Se deixar o campo vazio, a Mini Mesa cria um nome
  com a data e o horário da gravação, incluindo os segundos.
- Use o botão Iniciar gravação ou pressione F8 com a Mini Mesa em foco. O mesmo
  atalho encerra a gravação. O estado e o tempo gravado aparecem na própria guia;
  ao parar, uma mensagem informa o nome do arquivo salvo e sua duração.
- Um beep curto e discreto confirma que a gravação começou. Essa confirmação
  funciona mesmo quando os avisos sonoros gerais estão desativados.
- É preciso iniciar a mesa antes de gravar. Se ela estiver desligada, o programa
  avisa para iniciá-la, em vez de começar uma gravação sem receber áudio.

### Programas transmitidos: ajustes sem parar a mesa

- Na guia Dispositivos, escolha o microfone, a saída de áudio e, se desejar, o
  retorno. Marque os programas que quer transmitir, como NVDA ou navegador, e
  clique em Ativar mesa. Depois, abra a guia Gravar para salvar o áudio em arquivo.
- Agora você pode marcar ou desmarcar programas com a mesa em funcionamento.
  A mudança é aplicada na hora, sem precisar desativar e reativar a mesa.
- Se abriu um programa e ele ainda não aparece, use Atualizar programas
  e marque-o. Desmarcar um programa retira seu áudio da transmissão e mantém a
  mesa funcionando.
- Os itens da lista identificam o programa e seu estado, marcado ou desmarcado,
  facilitando a conferência com o leitor de telas. Ao alterar a seleção, a
  mensagem de estado informa se a mudança foi aplicada.
- A mistura simultânea de vários programas recebeu ajustes para reduzir cortes
  no áudio durante a transmissão e a gravação.

### Efeitos sonoros

- Ao acionar novamente um efeito que já está tocando, ele volta ao início.
  Repetir o mesmo atalho deixa de acumular várias cópias daquele som.
- Efeitos diferentes continuam podendo tocar ao mesmo tempo.

Agradecemos ao Paulo Santesso pelas implementações desta versão e a todos que
ajudam testando e relatando problemas. Sugestões e relatos de bugs são bem-vindos!

## 1.2.3 — 2026-09-09

Esta atualização reúne as correções mais recentes e relembra as novidades das
versões anteriores para que ninguém fique perdido ao atualizar.

### Correções desta versão

- A transmissão de programas ficou mais estável, sem alterar a velocidade ou a
  tonalidade do áudio capturado.
- Um pequeno pré-buffer reduz cortes no início e durante a reprodução dos programas.
- Reverb, modificadores de voz, efeitos criativos, limpeza da voz, redução de
  ruído, áudio 3D e o Painel de efeitos voltaram a funcionar na rota principal.
- O áudio dos programas continua sendo transmitido: o microfone passa pelos
  efeitos e os programas selecionados são misturados depois, com volume próprio.
- O Prompt de Comando não deve mais aparecer rapidamente ao abrir a Mini Mesa,
  atualizar a lista de programas ou iniciar a captura.
- Ouvir retorno voltou a ser uma caixa de seleção nativa, com estado mais claro
  para o NVDA.
- Ao marcar ou desmarcar um programa, o leitor de telas anuncia seu nome, PID e
  estado. Se a mesa estiver ativa, também avisa que a mudança valerá ao reativá-la.
- O instalador verifica os componentes necessários e fecha corretamente a versão
  anterior antes de atualizar os arquivos.

### Novidades recentes reunidas

- É possível selecionar um ou mais programas em execução e transmitir o áudio
  deles junto com o microfone para Discord, TeamTalk, gravadores e outros destinos.
- O microfone e os programas possuem volumes independentes, ajustáveis de 0% a 200%.
- O Painel de efeitos agora começa vazio e aceita os arquivos pessoais do usuário
  nos formatos WAV, MP3, FLAC e OGG.
- São dez páginas com até dez efeitos em cada uma. As páginas podem ser renomeadas,
  pesquisadas e reorganizadas, e os efeitos podem ser movidos entre elas.
- Vários arquivos podem ser adicionados de uma vez, com prévia individual antes
  da confirmação e verificação do espaço disponível na página.
- `Alt+1` a `Alt+0` escolhem as páginas; `Ctrl+1` a `Ctrl+0` tocam as dez posições
  da página atual; `Ctrl+Shift+0` para todos os efeitos.
- Atalhos globais opcionais permitem tocar efeitos mesmo com outro programa em foco.
- Os efeitos podem ser ouvidos no dispositivo de retorno sem obrigar o usuário a
  ouvir a própria voz.
- O menu de contexto permite tocar, renomear, substituir, mover e excluir efeitos
  sem apagar os arquivos originais do computador.
- A interface foi organizada nas guias Dispositivos, Voz e efeitos, Limpeza da
  voz, Áudio 3D e Painel de efeitos.
- Perfis salvam dispositivos, volumes, processamento, páginas e efeitos.
- Backups podem guardar somente as configurações ou incluir cópias dos áudios para
  transferência entre computadores.
- O diagnóstico acessível lista dispositivos e APIs de áudio e pode ser copiado
  para facilitar pedidos de suporte.
- O indicador textual do microfone informa sem sinal, nível baixo, adequado ou
  saturando sem repetir anúncios continuamente no NVDA.
- `Windows+M` mantém a Mini Mesa funcionando na bandeja. Ela pode ser restaurada
  pelo ícone e volta a aparecer no `Alt+Tab`.

## 1.2.2 — 2026-09-09

- Corrige a regressão crítica das versões 1.2.0 e 1.2.1 que fazia os controles
  aparecerem normalmente, mas enviava o áudio por uma rota sem processamento.
- Reativa reverb, modificadores de voz, efeitos criativos, modulações, ambientes,
  eco, limpeza de voz, redução de ruído, áudio 3D e o Painel de efeitos.
- Mantém a transmissão do áudio de programas: o microfone percorre toda a cadeia
  de efeitos e os programas selecionados são misturados depois, preservando o
  áudio original de cada aplicativo.
- Os volumes do microfone e dos programas continuam independentes e agora também
  funcionam na rota completa de efeitos.
- Impede que o Prompt de Comando apareça rapidamente ao abrir a Mini Mesa, listar
  programas ou iniciar o componente auxiliar de captura.
- Adiciona testes de regressão que exigem o motor completo na inicialização e
  comprovam, por amostras de áudio, a aplicação dos volumes e do processamento.

## 1.2.1 — 2026-09-09

- Corrige atualizações incrementais que podiam deixar de instalar o componente
  nativo `Placasom.exe` e outros arquivos novos do aplicativo.
- O atualizador agora solicita explicitamente o fechamento da Mini Mesa antes de
  substituir os arquivos da instalação.
- O instalador verifica a presença dos componentes essenciais antes de concluir e
  abrir a nova versão.
- Corrige a abertura da Mini Mesa ao final da instalação, inclusive quando a
  instalação do driver solicita a reinicialização do Windows.

## 1.2.0 — 2026-09-09

Esta versão adiciona a transmissão do áudio de outros programas junto com o
microfone e facilita a organização do Painel de efeitos.

### Transmissão do áudio de programas

- Agora é possível escolher um ou mais programas em execução e transmitir o
  áudio deles junto com o microfone para a saída virtual.
- A lista de programas fica na guia Dispositivos e pode ser atualizada sem
  reiniciar a Mini Mesa.
- A captura identifica cada programa pelo nome e pelo PID, permitindo escolher
  exatamente quais aplicativos serão transmitidos.
- Alterações na seleção feitas enquanto a mesa está ativa passam a valer na
  próxima ativação.
- Foram adicionados controles independentes para o volume do microfone e dos
  programas, ajustáveis de 0% a 200%.
- Os volumes podem ser alterados durante a transmissão.
- O novo motor nativo utiliza o WASAPI do Windows para capturar e misturar o
  microfone e os programas selecionados.
- O componente necessário para essa transmissão já acompanha o instalador.

### Adição de vários efeitos

- Agora é possível selecionar e adicionar vários arquivos ao Painel de efeitos
  de uma só vez.
- Cada áudio selecionado pode ser conferido individualmente antes da importação.
- Se uma prévia for cancelada, nenhum item daquele lote será adicionado
  parcialmente.
- A Mini Mesa verifica antecipadamente se há espaço suficiente na página para
  todos os arquivos escolhidos.
- Continuam sendo aceitos arquivos WAV, MP3, FLAC e OGG.

### Outros aprimoramentos

- Nomes e descrições de botões, listas, seletores, campos de busca e controles
  de ajuste ficaram mais claros.
- Os botões de efeitos anunciam seus estados de forma mais curta, evitando
  informações repetidas.
- A navegação durante a importação de vários arquivos ficou mais direta.

### Limitação desta versão

Nesta primeira etapa da migração para o motor nativo, o microfone e os programas
selecionados são enviados para a saída virtual sem os efeitos de voz, reverb,
redução de ruído, áudio 3D ou sons do Painel de efeitos. Esses recursos continuam
visíveis na interface, mas ainda não fazem parte da nova rota nativa.

## 1.1.0 — 2026-09-07

Esta é uma grande atualização da Mini Mesa de Som, com um painel de efeitos
totalmente pessoal, melhorias de acessibilidade, nova organização da interface
e ferramentas para facilitar configuração, suporte e troca de computador.

### Painel de efeitos pessoais

- O antigo conjunto de sons predefinidos foi substituído por um painel inicialmente
  vazio. Cada pessoa escolhe os próprios arquivos no computador.
- São dez páginas, com até dez efeitos em cada uma, totalizando cem posições.
- São aceitos arquivos WAV, MP3, FLAC e OGG, com até dez minutos e 256 MB por arquivo.
- `Ctrl+Shift+E` abre o Painel de efeitos e `F6` adiciona um som à página atual,
  mesmo quando a mesa está desligada.
- Antes de adicionar, é possível ouvir uma prévia no dispositivo de retorno. A
  prévia não abre o microfone nem envia o arquivo ao cabo virtual.
- `Alt+1` a `Alt+9` selecionam as páginas 1 a 9; `Alt+0` seleciona a página 10.
- `Ctrl+1` a `Ctrl+9` tocam as posições 1 a 9 da página atual; `Ctrl+0` toca a
  décima posição. `Ctrl+Shift+0` para todos os efeitos.
- `F2`, `F3` e `F4` continuam disponíveis para as três primeiras posições.
- Cada página pode receber um nome personalizado, como Memes, Aberturas ou Programa.
- A busca filtra a página pelo nome sem alterar a posição nem o atalho dos efeitos.
- Os efeitos podem ser movidos para cima, para baixo ou para outra página. A nova
  posição passa a definir automaticamente o atalho correspondente.
- A lista apresenta nomes e atalhos curtos para reduzir a leitura pelo NVDA.
- `Enter` toca o efeito selecionado e `Espaço` para todos os efeitos.
- O menu de contexto oferece Tocar, Renomear, Substituir arquivo, Mover, Excluir
  do painel e Parar todos. Ele abre pelo botão direito, tecla Aplicações,
  `Shift+F10` ou pelo botão Ações do efeito.
- Excluir remove apenas o cadastro da mesa e preserva o arquivo original. Uma
  confirmação acessível evita exclusões acidentais.
- Arquivos ausentes, muito grandes, longos ou inválidos produzem mensagens de erro
  acessíveis. Se o arquivo for movido, a opção Substituir permite localizá-lo.
- O instalador não distribui gravações ou efeitos sonoros predefinidos.

### Escuta dos efeitos e atalhos globais

- Os efeitos são ouvidos automaticamente no dispositivo de retorno escolhido,
  mesmo quando Ouvir retorno está desligado. Assim é possível gravar sem ouvir a
  própria voz e ainda conferir cada efeito em tempo real.
- Quando o retorno completo da voz é ligado, o efeito não é reproduzido em dobro.
- Em Ferramentas, Configurar atalhos globais, os comandos podem funcionar enquanto
  Discord, TeamTalk, gravadores e outros programas estão em foco.
- Os atalhos globais ficam desligados por padrão. É possível escolher `Ctrl` ou
  `Ctrl+Alt` para os efeitos e `Alt` ou `Alt+Shift` para as páginas.
- A mesa detecta combinações ocupadas por outros programas. Em caso de conflito,
  desativa o conjunto e libera os registros já feitos para não deixar atalhos presos.

### Interface e acessibilidade

- Os controles foram organizados nas guias Dispositivos, Voz e efeitos, Limpeza
  da voz, Áudio 3D e Painel de efeitos.
- `Ctrl+Tab` e `Ctrl+Shift+Tab` alternam as guias. Trocar de guia mantém o áudio e
  todos os efeitos ativos.
- Os botões informam ao leitor de telas a ação disponível e se o recurso está
  ligado ou desligado.
- O Painel de efeitos segue um fluxo direto: escolher a página, adicionar e
  navegar pela lista. O botão de adição anuncia a página que receberá o arquivo.
- Um indicador textual informa sem sinal, microfone baixo, nível adequado ou
  saturando. O NVDA só recebe um novo anúncio depois que o estado se estabiliza,
  evitando repetição excessiva.
- Avisos sonoros locais opcionais podem sinalizar quando a mesa liga, desliga ou
  muda de página. Esses avisos não são enviados à saída virtual.
- Uma janela acessível mostra as novidades uma vez após cada atualização. O texto
  permanece disponível em Ajuda, Novidades desta versão.
- Os presets experimentais de auto-tune e vocoder foram removidos porque não
  entregavam a afinação esperada. Configurações antigas são migradas com segurança.

### Perfis, backup e diagnóstico

- Perfis completos permitem salvar e recuperar dispositivos, processamento de
  voz, volumes, páginas e efeitos. A exclusão de perfil exige confirmação.
- Exportar backup cria um arquivo `.mmb` somente com configurações e caminhos ou
  um backup portátil contendo cópias dos áudios.
- Importar backup restaura as configurações e extrai os sons portáteis para a
  pasta de dados da Mini Mesa. Caminhos e tamanhos são validados antes da extração.
- Abrir diagnóstico mostra entradas, saídas, retornos, dispositivos selecionados
  e APIs de áudio. O relatório pode ser copiado e enviado ao suporte.

### Bandeja, dispositivos e estabilidade

- `Windows+M` oculta a mesa na bandeja sem interromper o áudio. Uma notificação
  curta explica que a janela pode ser restaurada pela bandeja do sistema.
- Ao restaurar pela bandeja, a janela volta a aparecer no `Alt+Tab`.
- Foi corrigida a condição que podia ocultar a janela novamente logo após sua
  restauração.
- Saídas disponíveis somente por MME ou DirectSound agora aparecem na lista de
  retorno mesmo quando o computador também possui dispositivos WASAPI.
- A continuidade do áudio foi reforçada ao alternar guias e controles, com filas
  separadas para impedir que problemas no retorno bloqueiem a gravação ou chamada.
- A atualização preserva preferências e efeitos pessoais já cadastrados.

### Instalador e verificação

- O instalador mantém o mesmo identificador das versões anteriores e atualiza a
  instalação existente sem apagar as preferências do usuário.
- A instalação opcional do VB-CABLE reconhece instalações existentes, inclusive
  dispositivos desativados, e preserva os dispositivos padrão de reprodução,
  comunicação e gravação.
- O pacote inclui explicitamente a ajuda, as novidades, extensões Markdown,
  bibliotecas nativas do RNNoise e dados do áudio espacial HRTF.
- A geração do instalador agora exige um autoteste do executável isolado do ambiente
  de desenvolvimento. Ele verifica interface, ajuda, novidades, dispositivos,
  Pedalboard, RNNoise, HRTF, perfis, backup, diagnóstico e os formatos WAV, MP3,
  FLAC e OGG.
- O instalador é acompanhado por um arquivo SHA-256, usado pelo atualizador para
  confirmar a integridade antes de executar a instalação.

### Como começar

1. Abra o Painel de efeitos com `Ctrl+Shift+E`.
2. Escolha uma página com as setas ou com `Alt+1` a `Alt+0`.
3. Pressione `F6`, escolha um arquivo e use Ouvir prévia se desejar conferi-lo.
4. Confirme a adição. A posição na lista define o atalho `Ctrl` correspondente.
5. Ative a mesa e use `Ctrl+1` a `Ctrl+0` para tocar os efeitos da página atual.

Para restaurar a janela depois de `Windows+M`, pressione `Windows+B`, localize
Mini Mesa de Som, abra o menu com a tecla Aplicações ou `Shift+F10` e escolha
Abrir Mini Mesa de Som.

## 1.0.0 — 2026-09-01

- Posicionamento binaural 3D por coordenadas X, Y e Z.
- Movimento espacial automático por frente, direita, trás, esquerda, cima e baixo.
- Controle acessível de velocidade e migração das preferências horizontais antigas.
- Soundboard acessível com cinco efeitos simultâneos, atalhos de teclado e mistura na rota virtual.
- Suporte a pacote pessoal com pistola, metralhadora, palmas, air horn de DJ e locução personalizada.
- Soundboard inserido antes do reverb e do áudio espacial para acompanhar o estado da mesa.
- Descoberta renovada de dispositivos e preferência por WASAPI compartilhado.
- Efeitos de voz, modulações, ambientes e controles profissionais de áudio.
- Volume e ducking do soundboard, além de reprodução de arquivo personalizado.
- Ajuda acessível em F1 herdada do README, com navegação web por cabeçalhos e modo de texto contínuo.
- Rótulos MSAA estáveis para sliders e correções de inicialização da interface.
- Endurecimento concorrente do RNNoise e limpeza segura de atualizações incompletas.
- Nome definitivo “Mini Mesa de Som”, com migração das preferências e compatibilidade com os sons pessoais antigos.

### Instalação

Baixe `MiniMesaDeSom-Setup-1.0.0.exe` nos arquivos da release. O instalador usa o
mesmo identificador da versão anterior e atualiza a instalação existente sem
apagar as preferências do usuário.

## 0.1.0 — 2026-08-27

Primeira versão pública da Mini Mesa de Som.

- Interface acessível para teclado e leitores de tela.
- Reverb em tempo real com controle simplificado.
- Redução de ruído RNNoise opcional e local.
- Áudio espacial binaural com HRTF MIT KEMAR.
- Rota principal WDM-KS restaurada após comparação com o instalador anterior.
- Retorno local experimental, com fila não bloqueante isolada da gravação.
- Preferências persistentes e funcionamento na bandeja do sistema.
- Atualizador integrado com consulta ao GitHub e validação SHA-256.
- Instalador acessível para Windows com instalação opcional do VB-CABLE.
- Diálogo de boas-vindas na primeira inicialização.

### Instalação

Baixe `MiniMesaDeSom-Setup-0.1.0.exe` nos arquivos da release e execute-o. A
instalação do aplicativo não exige privilégios administrativos. A opção do
VB-CABLE pode solicitar permissão de administrador porque instala um driver de
áudio no Windows.

O instalador desta primeira versão ainda não possui assinatura digital. Por
isso, o Microsoft Defender SmartScreen pode exibir um aviso antes da execução.
