# Plugin Snapmaker

O plugin Snapmaker permite controlar uma ou várias impressoras Snapmaker a partir do Jeedom:

- acompanhar o estado da impressora (ligação, trabalho em curso, progresso, temperaturas, módulos...);
- armazenar os ficheiros de impressão no Jeedom, enviá-los para a impressora e iniciar um trabalho;
- ajustar os valores de referência (temperaturas, velocidade, deslocamento Z...), deslocar os eixos, enviar código G;
- desligar a alimentação da impressora no final do trabalho (com uma tomada ligada);
- retomar uma impressão 3D interrompida (Snapmaker 2.0, funcionalidade experimental).

## Dispositivos compatíveis

| Tipo | Modelos | Comunicação |
| --- | --- | --- |
| **Snapmaker 2.0 (série A)** | A150, A250, A350 e variantes T, módulos de impressão 3D (1 ou 2 bicos), laser, CNC, caixa, módulo rotativo | API HTTP Snapmaker, porta 8080, token validado no ecrã da impressora |
| **Snapmaker U1 (Klipper)** | U1 (trocador de ferramentas de 4 cabeças) | API Moonraker, porta 7125 |

Cada tipo tem os seus próprios comandos e o seu próprio widget.

## Requisitos prévios e instalação

- Jeedom 4.4 ou superior.
- Dependência: `python3-requests`, instalada automaticamente pelo Jeedom (bloco **Dependências** da página do plugin).
- O Jeedom e as impressoras têm de estar na mesma rede. Recomenda-se um endereço IP fixo (alocação DHCP reservada) para cada impressora.

## Configuração do plugin

Página **Plugins → Gestão de plugins → Snapmaker**:

- **Porta do daemon** (12100 por predefinição): porta TCP local utilizada pelo Jeedom para enviar comandos ao daemon. Deve estar livre. É utilizada apenas uma porta, independentemente do número de impressoras.
- **Ciclo de envio para o Jeedom** (0,5 s por predefinição): o serviço agrupa os valores de todas as impressoras e transmite-os ao Jeedom a este ritmo.

O daemon reinicia automaticamente quando um destes valores se altera.

### Um único serviço para todas as impressoras

O plugin utiliza um único daemon (`snapmakerd`). Neste serviço, cada impressora tem as suas próprias tarefas:

- uma tarefa de ligação e consulta do estado;
- uma fila de comandos, executados pela ordem em que chegam.

Uma operação demorada, como o envio de um ficheiro grande para uma impressora, ocupa apenas a fila dessa impressora. As outras impressoras continuam a ser consultadas e controladas normalmente. Durante um envio, a consulta da impressora em questão também continua.

O demonio apenas transmite ao Jeedom os valores que sofreram alterações, além de um envio completo a cada 5 minutos.

## Adicionar uma impressora

1. Na página do plugin, clique no botão **Adicionar** correspondente ao tipo da sua máquina (*Adicionar Snapmaker 2.0* ou *Adicionar Snapmaker U1*).
2. Atribua um nome ao equipamento.
3. Introduza os parâmetros e, em seguida, guarde.

> **O tipo de máquina é selecionado no momento da criação e não pode ser alterado**: os comandos e o widget dependem desse tipo. Para outro tipo de máquina, crie um novo equipamento.

Definições da impressora:

- **Endereço IP**: endereço IP (ou nome do anfitrião) da impressora.
- **Token** (apenas Snapmaker 2.0): preenchido automaticamente na primeira ligação. O botão «Apagar» reinicia-o. Em seguida, guarde as alterações e volte a ligar a impressora para solicitar uma nova autorização.

Alimentação externa (opcional), se a impressora estiver ligada a uma tomada:

- **Estado da tomada**: comando de informação (0 ou 1) da tomada.
- **Comando «on»** / **Comando «off»**: comandos que acionam a tomada. O comando «off» também serve para o desligamento automático.

A duplicação de um equipamento mantém o tipo de máquina, mas não o token.

## Primeira ligação

### Snapmaker 2.0

1. Ligue a impressora e, em seguida, clique em **Ligar** no widget.
2. O widget exibe *Confirme a ligação no ecrã da impressora*: aceite o pedido no ecrã tátil.
3. O token é registado automaticamente. As ligações seguintes já não requerem validação.

Se a impressora recusar o token registado (por exemplo, após uma reinicialização), o plugin solicita automaticamente uma nova autorização.

### Snapmaker U1

A API Moonraker da impressora deve estar acessível na porta 7125. Clique em **Ligar**: não é necessária qualquer validação.

## O widget

Três painéis, acessíveis através dos ícones no canto inferior direito do widget:

- **Menu**: estado e configurações da impressora, organizadas em secções expansíveis (clique no título de uma secção).
- **Ficheiros**: ficheiros armazenados no Jeedom.
- **Eixos**: deslocamentos manuais e consola G-code. Este painel está disponível quando a impressora está ligada e em repouso (também em pausa, no caso da U1).

O ícone no canto superior direito do widget atualiza a lista de ficheiros.

### Secção «Impressora» (comum)

- Ligação/desligamento e religação automática.
- Estado da impressora.
- Durante um trabalho: pausa, retoma, paragem (com confirmação), ficheiro em curso, progresso, tempo decorrido e tempo restante.
- Instruções relativas à velocidade e ao deslocamento Z. Defina o valor com **-** / **+** (ou introduza-o) e, em seguida, confirme com o botão verde.

### Snapmaker 2.0

- **Módulos**: ferramenta montada, caixa, módulo rotativo, botão de paragem de emergência, purificador de ar.
- **Ferramenta**: indicação adaptada à ferramenta montada.
  - Impressão 3D: temperaturas e valores de referência da base e do bico (ou dos dois bicos), filamento, carregamento/descarregamento.
  - Laser: câmara, potência, distância focal, erros.
- **Caixa** (se existir): iluminação, ventilação, pausa se a porta estiver aberta, estado da porta.
- **Eixos**: X, Y, Z, extrusora(s), eixo B, caso exista o módulo rotativo. Para o laser e o CNC: regulação da potência (10 a 50 %), definição da origem de trabalho e regresso a essa origem.

### Snapmaker U1

- **Cabeças**: para cada uma das 4 cabeças (T0 a T3), temperatura e valor de referência, tipo e cor do filamento, alerta caso não seja detetado nenhum filamento. Um botão ativa a cabeça; a cabeça ativada fica destacada.
- Plataforma: temperatura e valor de referência. Carregamento/descarregamento do filamento (macros `LOAD_FILAMENT` / `UNLOAD_FILAMENT` (do firmware).
- **Caixa**: temperatura, iluminação, velocidade do ventilador da divisão e do ventilador da caixa.
- Camada em curso / número de camadas durante um trabalho.
- Uma faixa vermelha indica um estado anormal do Klipper (paragem de emergência, erro...).

### Alimentação (comum)

Se estiver configurada uma tomada inteligente: estado da tomada, botões **Ligar** / **Desligar**. O desligamento é recusado durante uma tarefa.

## Ficheiros

- **Adicionar um ficheiro**: envio de um ficheiro para o Jeedom (máximo de 500 MB). Formatos aceites: `.gcode`, `.nc`, `.cnc` (Snapmaker 2.0) e `.gcode` (U1).
- Selecione um ficheiro da lista para ver as suas informações, lidas no cabeçalho do ficheiro: duração estimada, número de linhas, tipo, ferramenta, eixo rotativo.
- **Iniciar**: envia o ficheiro para a impressora e inicia o trabalho. Este botão só está ativo se a impressora estiver ligada, em modo de repouso e se o ficheiro corresponder à ferramenta montada (Snapmaker 2.0).
- **Enviar para a impressora**: copia o ficheiro para a impressora sem iniciar o trabalho de impressão.
- **Descarregar** / **Eliminar**.

Os ficheiros estão armazenados no diretório `data/` do plugin. Só estão acessíveis aos utilizadores ligados ao Jeedom.

### Retomar uma impressão interrompida (Snapmaker 2.0, experimental)

Após uma interrupção (por exemplo, de corrente) durante uma impressão 3D:

1. Não toque nos eixos da impressora, para não deslocar a posição de reinício.
2. O ficheiro a imprimir deve estar sempre na lista e a impressora deve estar **desligada** do Jeedom.
3. Selecione este ficheiro e clique em **Retomar**.
4. O plugin cria o ficheiro `reprise_<nom du fichier>`. Este sistema restabelece as temperaturas (enquanto se aguarda o aquecimento), a extrusão e a altura da camada interrompida, e depois retoma a impressão na linha em que esta parou.
5. Ligue a impressora e inicie o ficheiro `reprise_...`. Fique atento ao início da recuperação.

## Reconexão automática e desligamento automático

- **Reconexão automática**: se estiver ativada, o Jeedom tenta restabelecer a ligação a cada minuto enquanto a impressora estiver desligada (impressora desligada e depois ligada novamente, falha de rede...).
- **Desligamento automático** (secção Alimentação, durante um trabalho): no final do trabalho, o Jeedom desliga a impressora e, em seguida, desliga-a com o comando «off» da tomada. A opção desativa-se automaticamente a seguir.

## Comandos

Os comandos de ação do subtipo *message* esperam um valor no campo «message». Para os cenários:

- `start` e `sendfile` : nome do ficheiro (tal como aparece na lista);
- instruções: apenas o valor, sem unidade (`210`, `0.05`...).

Algumas ações são recusadas consoante o estado da impressora, indicado na coluna *Condição* (`IDLE` em repouso, `RUNNING` em desenvolvimento, `PAUSED` (em pausa). Uma recusa é indicada pelo código 5 em `returnstatus`.

Os comandos criados por uma versão anterior mantêm o seu nome; os nomes abaixo referem-se aos novos equipamentos.

### Comandos comuns

| Informação | Nome | Valor |
| --- | --- | --- |
| `statusconnect` | Estado da ligação | 0 desligada, 1 ligada, 2 à espera de validação |
| `printStatus` | Imprimir estado | `IDLE`, `RUNNING`, `PAUSED`... |
| `autoconnect` | Reconexão automática | 0 / 1 |
| `autoshutdown` | Desligamento automático | 0 / 1 |
| `returnstatus` | Devolução de encomendas | `<commande> : <code>`, ver abaixo |
| `filelist` | Lista de ficheiros | JSON |
| `fileName` | Ficheiro em curso | texto |
| `progress` | Progresso | digital, de 0 a 1 |
| `elapsedTime` | Tempo decorrido | digital (s) |
| `remainingTime` | Tempo restante | digital (s) |
| `estimatedTime` | Duração estimada | digital (s) |
| `heatedBedTemperature` | Temperatura da bandeja | digital (°C) |
| `heatedBedTargetTemperature` | Temperatura de referência da bandeja | digital (°C) |
| `offsetZ` | Desvio Z | digital (mm) |
| `homed` | Origem | `true` / `false` |
| `led` | Iluminação | 0 a 100 |

| Ação | Nome | Subtipo | Condição |
| --- | --- | --- | --- |
| `refresh` | Atualizar (lista de ficheiros) | outros | |
| `connect` / `disconnect` | Ligar / Desligar | outros | |
| `setautoconnect` / `unsetautoconnect` | Ativar/desativar a reconexão automática | outros | |
| `setautoshutdown` / `unsetautoshutdown` | Ativar/desativar o desligamento automático | outros | |
| `start` | Iniciar um ficheiro | mensagem | se estiver inativo |
| `sendfile` | Enviar um ficheiro | mensagem | se estiver inativo |
| `pause` | Pausa | outro | se estiver em execução |
| `resume` | Retomar | outro | se PAUSADO |
| `stop` | Parar | outro | exceto IDLE |
| `reload` / `unload` | Carregar/descarregar o filamento | outros | exceto RUNNING |
| `settempbed` | Ajustar o valor de referência do patamar | mensagem | |
| `setzoffset` | Ajustar o desvio Z | mensagem | |
| `setlight` / `unsetlight` | Acender/apagar a luz | outros | |

### Snapmaker 2.0

| Informação | Nome | Valor |
| --- | --- | --- |
| `headType` | Tipo de cabeça | 1 impressão 3D, 2 CNC, 3/4/6/7 laser, 5 impressão 3D com 2 bicos |
| `toolHead` | Ferramenta | texto |
| `hasEnclosure` | Caixa presente | `true` / `false` |
| `nozzleTemperature` / `nozzleTargetTemperature` | Temperatura / valor de referência do bico | digital (°C) |
| `nozzleTemperature1` / `nozzleTargetTemperature1` | Temperatura / valor de referência do bico 1 | digital (°C) |
| `nozzleTemperature2` / `nozzleTargetTemperature2` | Temperatura / valor de referência do bico 2 | digital (°C) |
| `isFilamentOut` | Filamento ausente | `true` / `false` |
| `saveworkSpeed` | Velocidade de funcionamento | digital (%), último valor de referência enviado |
| `totalLines` / `currentLine` | Número de linhas / linha atual | digital |
| `laserCamera`, `laserPower`, `laserFocalLength`, `laser10WErrorState` | Módulo laser | texto |
| `enclosure`, `rotaryModule`, `emergencyStopButton`, `airPurifier` | Módulos disponíveis | `true` / `false` |
| `isEnclosureDoorOpen`, `doorSwitchCount`, `stopIfEnclosureDoorOpen`, `isReady`, `isDoorEnabled` | Caixa | texto |
| `fan` | Ventilação com caixa | 0 / 1 |

| Ação | Nome | Subtipo | Condição |
| --- | --- | --- | --- |
| `execcomande` | Enviar um comando G-code | mensagem | se estiver em IDLE |
| `settempnozzle` | Ajustar o valor de referência do bico | mensagem | |
| `settempnozzle1` / `settempnozzle2` | Definir o valor de referência do bico 1 / 2 | mensagem | |
| `setspeed` | Ajustar a velocidade de funcionamento | mensagem | |
| `setfan` / `unsetfan` | Ligar/desligar a ventilação | outros | |
| `setpauseifopen` / `unsetpauseifopen` | Ativar/desativar a pausa com a porta aberta | outros | |

### Snapmaker U1

| Informação | Nome | Valor |
| --- | --- | --- |
| `klipperState` | Estado da impressão do Klipper | `standby`, `printing`, `paused`, `complete`, `cancelled`, `error` |
| `klippyState` | Estado do Klipper | `ready`, `startup`, `shutdown`, `error` |
| `currentLayer` / `totalLayers` | Camada atual / número de camadas | digital |
| `activeExtruder` | Cabeça ativa | digital, 1 a 4 (1 = T0) |
| `nozzleTemperature1` em `4` | Temperatura dos bicos 1 a 4 | digital (°C) |
| `nozzleTargetTemperature1` em `4` | Valor de referência dos bicos 1 a 4 | digital (°C) |
| `filamentType1` em `4` | Filamento para cabeças 1 a 4 | texto (PLA, PETG...) |
| `filamentColor1` em `4` | Cor do filamento da cabeça 1 a 4 | `#RRGGBB` |
| `filamentDetected1` em `4` | Filamento detetado nas cabeças 1 a 4 | `true` / `false` |
| `chamberTemperature` | Temperatura do compartimento | digital (°C) |
| `speedFactor` | Velocidade | digital (%) |
| `fanSpeed` | Ventilador de sala | digital (%) |
| `chamberFanSpeed` | Ventilador de caixa | digital (%) |

| Ação | Nome | Subtipo | Condição |
| --- | --- | --- | --- |
| `execcomande` | Enviar um comando G-code | mensagem | exceto RUNNING |
| `settempnozzle1` em `4` | Definir o valor de referência dos bicos 1 a 4 | mensagem | |
| `selecttool` | Selecionar a cabeça (1 a 4) | mensagem | exceto RUNNING |
| `setspeed` | Ajustar a velocidade (%) | mensagem | |
| `setfanspeed` | Ajustar o ventilador da divisão (0 a 100 %) | mensagem | |
| `setchamberfan` | Ajustar a ventilação da caixa (0 a 100 %) | mensagem | |

### Códigos de retorno (`returnstatus`)

O comando `returnstatus` assume o valor `<commande> : <code>` após cada ação. O widget apresenta uma notificação correspondente.

| Código | Significado |
| --- | --- |
| 200 a 299 | Sucesso (código HTTP devolvido pela impressora) |
| 1 | Ficheiro não encontrado no Jeedom |
| 2 | Formato de ficheiro não suportado ou envio recusado |
| 3 | Comando não reconhecido por este tipo de impressora |
| 4 | Impressora não ligada |
| 5 | Comando recusado pelo Jeedom devido ao estado atual da impressora |
| 6 | Erro de comunicação com a impressora |
| outro | Erro devolvido pela impressora (código HTTP) |

## Informações

- A calibração e a atualização do firmware não estão disponíveis no plugin: efetue-as a partir do ecrã da impressora.
- O laser e o CNC podem ser ativados a partir do painel «Eixos» até 50 % da sua potência. No caso do laser, ative-o apenas nas proximidades da máquina, por um curto período de tempo e com as proteções adequadas.
- Snapmaker 2.0: uma impressão não arranca se o sensor de filamento não detetar filamento. Em caso de problema com o sensor, o comando G-code `M412 S0` desativa-o e `M412 S1` Reativa-o. Se estiver desativado, certifique-se de que tem filamento suficiente.
- Plugin testado numa Snapmaker 2.0 A350T com os módulos de impressão 3D, laser de 1,6 W e 20 W, CNC e caixa. Modelos semelhantes deverão funcionar.

## Resolução de problemas

- **O serviço não arranca**: consulte o registo `snapmakerd`.
  - *Problemas de comunicação em rede*: o daemon não consegue estabelecer ligação com o Jeedom; verifique a configuração de rede do Jeedom (acesso interno).
  - Erro de socket: a porta do daemon já está a ser utilizada; escolha outra na configuração do plugin.
- **A impressora não se liga**: verifique o endereço IP e certifique-se de que a impressora está ligada e acessível a partir do Jeedom (porta 8080 para a Snapmaker 2.0, 7125 para a U1). Os registos `snapmaker` (Jeedom) e `snapmakerd` (demónio) detalha cada tentativa; coloque o plugin no modo *debug* para obter mais detalhes.
- **Snapmaker 2.0: a confirmação não aparece no ecrã**: reinicie o token no equipamento, guarde e volte a ligar.

Se tiver alguma dúvida ou sugestão, abra um issue no GitHub do plugin: https://github.com/vampi62/jeedom_snapmaker ou visite o fórum da Comunidade Jeedom: https://community.jeedom.com/

## Para os programadores

### Organização do código

| Elemento | Função |
| --- | --- |
| `core/config/machines/common.json` | Comandos comuns a todos os tipos |
| `core/config/machines/<type>.json` | Definição de um tipo: rótulo, imagem, widget, extensões de ficheiros, comandos |
| `core/class/snapmaker.class.php` | Equipamento: criação de comandos, daemon, callback, ficheiros, widget |
| `core/php/snapmaker.inc.php` | Callback do daemon (protegido pela chave API) |
| `core/ajax/snapmaker.ajax.php` | Ficheiros: envio, eliminação, transferência, recuperação |
| `core/template/dashboard/<type>.html` | Widget de um tipo de máquina |
| `core/template/dashboard/parts/*.html` | Elementos comuns dos widgets: base JS/CSS, ligação, trabalho em curso, alimentação, ficheiros, eixos, barra de navegação |
| `resources/snapmakerd/snapmakerd.py` | Demónio: socket único, distribuição de mensagens por impressora |
| `resources/snapmakerd/machines/<type>.py` | Comunicação com um tipo de máquina |

### Definição dos comandos (`core/config/machines/*.json`)

Cada comando é descrito por `logicalId`, `name` (escrito `{{Nom}}`, ver *Traduções*), `type` (`info` / `action`) e `subType`. Chaves opcionais:

- `unit` ; `visible` (`false` (para ocultar o comando aquando da criação); `repeatEvent` (repetir eventos idênticos);
- `daemon` : comando enviado ao daemon (método `cmd_<daemon>` da classe Python);
- `params` : parâmetros fixos transmitidos ao daemon (por exemplo, `{"tool": 2}`) ; `value` : valor fixo (caso contrário, a mensagem, o controlo deslizante ou o menu de seleção do comando);
- `requireStatus` / `forbidStatus` : estados (`printStatus`) para os quais a ação é autorizada/recusada;
- `file` : o valor é um nome de ficheiro do diretório `data/` da impressora;
- `storeInfo` : o valor enviado também é registado neste comando info;
- `local` : ação processada pelo Jeedom sem o daemon (`refreshFiles`, ou `setInfo` com `info` e `value`).

Os comandos em falta são criados sempre que o equipamento é guardado. O tipo e o subtipo dos comandos existentes são atualizados.

### Adicionar um tipo de aparelho

1. Criar `core/config/machines/<type>.json` (texto, imagem, `widget`, `fileExtensions`, comandos).
2. Criar o widget `core/template/dashboard/<widget>.html` reunindo os fragmentos comuns (`#part:core#`, `#part:connection#`, `#part:job#`, `#part:power#`, `#part:files#`, `#part:axes#`, `#part:footer#` (por último).
3. Criar `resources/snapmakerd/machines/<type>.py` : uma classe que herda de `Machine` com `TYPE`, `DEFAULT_PORT`, `open_session()`, `poll()` (dicionário `{logicalId: valeur}`) e os métodos `cmd_<commande>(value, params)`. Declará-la em `machines/__init__.py`.

### Traduções

O plugin utiliza o mecanismo de tradução do Jeedom: nenhum texto apresentado está codificado de forma rígida.

- PHP: `__('Texte', __FILE__)` ;
- páginas, JS do ambiente de trabalho e modelos de widgets: `{{Texte}}` ;
- textos utilizados pelo JS de um widget: colocados num elemento oculto (`<span data-sm-text="clé">{{Texte}}</span>` em `parts/core.html`) e lidos com `sm.text('clé')` : uma tradução que contenha um apóstrofo não pode interferir com o JS;
- ficheiros de definição `core/config/machines/*.json` : `label`, `description` e `name` estão escritos `{{Texte}}` e traduzidos com a chave do respetivo ficheiro JSON.

Cada modelo e cada fragmento de widget é traduzido com o seu próprio caminho (`loadWidgetTemplate()`). Os ficheiros `core/i18n/*.json` são gerados pelo fluxo de trabalho de tradução do GitHub (push no ramo `beta`) a partir destes textos: não é preciso escrever nada à mão.

### Protocolo entre o Jeedom e o daemon

- Jeedom para o daemon (uma linha JSON por ligação no socket local):
  - `{"apikey", "cmd": "printer_add", "id", "config": {"type", "name", "host", "token", "autoconnect"}}` : adição ou atualização de uma impressora;
  - `{"apikey", "cmd": "printer_remove", "id"}` : remoção de uma impressora;
  - `{"apikey", "cmd": "<commande>", "id", "value", "params", "config"}` : comando para uma impressora (`connect` e `disconnect` (incluído).
- Daemon para o Jeedom (callback HTTP):
  - `{"daemonStarted": "1"}` no arranque: o Jeedom devolve então a lista das impressoras ativas;
  - `{"devices": {"<id>": {"<logicalId>": valeur}}}` : valores dos comandos info, ou `token` (ficha produzida pela Snapmaker 2.0).
