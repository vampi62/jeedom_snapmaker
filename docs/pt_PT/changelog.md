# Registo de alterações do plugin Snapmaker

>**IMPORTANTE**
>
>Se não houver informações sobre a atualização, isso significa que esta diz respeito apenas à atualização da documentação, da tradução ou do texto.

# 08/12/2026 (beta)

>**IMPORTANTE**
>
>A porta do daemon passa agora a ser definida na configuração do plugin (uma única porta para todas as impressoras). A atualização retoma automaticamente a porta da primeira impressora. Não se esqueça de reiniciar as dependências, caso o Jeedom o solicite.

- um único serviço para todas as impressoras: cada impressora tem a sua própria fila de comandos; o envio de um ficheiro de grande dimensão já não bloqueia as outras impressoras nem a consulta da impressora em questão
- porta e ciclo do daemon na configuração do plugin (e não mais por equipamento), reinício automático do daemon quando estes mudam
- tipo de máquina selecionado aquando da criação (um botão «Adicionar» por tipo) e que não pode ser alterado posteriormente
- um widget por tipo de máquina (Snapmaker 2.0 / Snapmaker U1) construído a partir de fragmentos comuns
- suporte completo para a Snapmaker U1: 4 cabeças (temperaturas, valores de referência, filamento, cabeça ativa), câmara (iluminação, ventiladores, temperatura), camadas, estado do Klipper
- comandos descritos em ficheiros de definição por tipo (core/config/machines), temperaturas e horas em comandos numéricos com unidade
- o daemon agora só reporta os valores alterados
- correção: o callback do daemon estava a ser bloqueado pelo ficheiro .htaccess do core/php
- correção: vários widgets Snapmaker na mesma página (envio de ficheiros para a impressora errada)
- correção: desativação da pausa com a porta aberta, seletores de comando da alimentação externa, imagem dos equipamentos
- correção: reinício da impressão (bico duplo, espera pelo aquecimento antes de recomeçar)
- segurança: os ficheiros já não estão acessíveis sem estar ligado ao Jeedom; os nomes dos ficheiros são controlados (já não é possível utilizar caminhos relativos)
- confirmação antes de encerrar uma tarefa ou eliminar um ficheiro
- dependências: apenas o python3-requests é necessário (gerido pelo Jeedom), Jeedom 4.4 ou superior
- traduções: todos os textos passam pelo mecanismo do Jeedom, incluindo os nomes dos comandos e os tipos de máquina dos ficheiros de definição (traduzidos com a chave do respetivo ficheiro JSON)

# 01/09/2024
- remoção dos últimos comandos jQuery e substituição por comandos JavaScript
- tradução automática disponível em 6 idiomas (fr_FR, en_US, es_ES, de_DE, it_IT, pt_PT)

# 20/04/2024
eliminação da maioria dos comandos jQuery para os substituir por comandos JavaScript

# 19/01/2024

- tipo genérico a aplicar aos comandos para as aplicações móveis
- os comandos do tipo «ação» que requerem um parâmetro são agora do tipo «mensagem» (start, sendfile, settemp, setspeed, setzoffset) para os cenários
    - para os comandos «start» e «sendfile», indique o nome do ficheiro que pretende enviar
    - Para os comandos settemp, setspeed e setzoffset, envie o valor que pretende aplicar (sem °C, mm, apenas o número)

# 06/01/2024

- adição de comandos para o módulo de impressão 3D com 2 extrusores
- adição do comando para os módulos de gravação a laser (testar com o módulo de 1600 mW); o módulo de 20 W não é reconhecido corretamente pela API da Snapmaker
- eliminação do cron 30
- A imagem predefinida para os ficheiros e o widget já não causa bloqueios com ficheiros provenientes de outros programas de corte que não o Luban

# 06/09/2023

- notificação de devolução de encomenda
- exibição de uma mensagem durante o upload de um ficheiro para a impressora

# 30/08/2023

- botão para criar um ficheiro de retoma caso a impressão tenha sido interrompida (na lista de ficheiros, selecione aquele que está a imprimir) (! não volte ao início nem retire a impressão do tabuleiro)

# 26/08/2023

- Se tiver configurado a alimentação da sua máquina, pode programar o desligamento da impressora assim que o trabalho estiver concluído.
- configurar o «workorigin» para o módulo CNC e laser
- seleção automática da porta a utilizar pelo daemon para cada Snapmaker

# 23/08/2023

- carregar ficheiros NC e CNC no plugin
- adição de informações sobre os ficheiros selecionados (tempo de trabalho, se for um módulo rotativo, tipo de máquina, tipo de ferramenta)
- bloqueio dos botões se a impressora não estiver ligada
- bloqueio do botão «Start» se o ficheiro selecionado não for compatível com a máquina (tipo de ferramenta, tipo de máquina, módulo rotativo)

# 20/08/2023

- publicação do plugin
