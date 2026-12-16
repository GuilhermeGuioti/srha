#!/usr/bin/env python3
"""Gera o manual técnico (implantação e operação) do SRHA (PDF).

Uso: python3 docs/manual/tecnico/build.py                    tema editorial (manual-tecnico-srha-novo.pdf)
     python3 docs/manual/tecnico/build.py --tema classico    tema original (manual-tecnico-srha.pdf)
Para a TI que vai instalar, publicar e manter o sistema na própria infraestrutura. Todo fato sai do repositório
(README, package.json, schema, migrations, código de autenticação) ou de teste feito no sistema rodando.
"""
import os
import sys

sys.path.insert(0, os.path.expanduser('~/.claude/skills/criar-manual/scripts'))
from manual_lib import Config, capa, codigo, dica, fluxo, gerar, paginas, secao, sumario, tabela  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
TEMA = sys.argv[sys.argv.index('--tema') + 1] if '--tema' in sys.argv else 'editorial'
BASE = dict(pasta=AQUI, titulo='Manual técnico', sistema='SRHA', versao='1.0', data='dezembro de 2026',
            cliente='Centro Universitário Barão de Mauá', logo_cliente='../../../public/logo-barao.png',
            cor='#00679e', orientacao='retrato')
if TEMA == 'classico':
    cfg = Config(**BASE, tema='classico', fonte="'Inter', 'Noto Sans', 'DejaVu Sans', sans-serif")
else:
    # IBM Plex, as mesmas fontes do PDF oficial do SRHA (lib/pdf/fontes).
    cfg = Config(**BASE, tema='editorial', arquivo='manual-tecnico-srha-novo.pdf', html='manual-novo.html',
                 fonte="'IBM Plex Sans', 'Noto Sans', sans-serif", fonte_titulo="'IBM Plex Serif', 'Noto Serif', serif",
                 fonte_mono="'IBM Plex Mono', 'DejaVu Sans Mono', monospace")

ESTILO = '''<style>
h3.sub { font-size: 12pt; margin: 5mm 0 2mm; }
td code, li code, p code { white-space: nowrap; }
.rec { color: #92400e; font-weight: 600; }
</style>'''

ESTILO_EDITORIAL = '''<style>
@font-face { font-family: 'IBM Plex Sans'; src: url('../../../lib/pdf/fontes/IBMPlexSans-Regular.woff'); font-weight: 400; }
@font-face { font-family: 'IBM Plex Sans'; src: url('../../../lib/pdf/fontes/IBMPlexSans-SemiBold.woff'); font-weight: 600; }
@font-face { font-family: 'IBM Plex Serif'; src: url('../../../lib/pdf/fontes/IBMPlexSerif-SemiBold.woff'); font-weight: 600; }
@font-face { font-family: 'IBM Plex Mono'; src: url('../../../lib/pdf/fontes/IBMPlexMono-Medium.woff'); font-weight: 500; }
h3.sub { font-size: 12.5pt; margin: 5.5mm 0 2.2mm; }
td code, li code, p code { white-space: nowrap; }
.rec { font: 600 6.6pt var(--f); letter-spacing: .14em; text-transform: uppercase; background: #fdf3dc; color: #8a4b00;
  padding: .5mm 1.6mm; margin-right: 1mm; }
</style>'''

REC = '<span class="rec">Recomendação:</span> '


def sub(titulo):
    return '<h3 class="sub">%s</h3>' % titulo


def junto(*partes):
    """Mantém título e conteúdo na mesma página."""
    return '<div style="break-inside: avoid">%s</div>' % ''.join(partes)


def corpo():
    abertura = capa(cfg, 'Implantação, configuração e operação do Sistema de Relatório de Horas Atividades.',
                    destaques=[('Arquitetura', 'Como as peças se ligam e o que cada uma exige.'),
                               ('Implantação', 'Do código ao sistema no ar, na infraestrutura da instituição.'),
                               ('Operação', 'Rotinas, segurança, chaves e problemas comuns.')])

    indice = secao('Conteúdo', 'Sumário', sumario([
        ('1', 'Visão geral'), ('2', 'Arquitetura'), ('3', 'Requisitos de infraestrutura'), ('4', 'Instalação'),
        ('5', 'Variáveis de ambiente'), ('6', 'Banco de dados'), ('7', 'Autenticação e perfis'),
        ('8', 'Microsoft Entra ID'), ('9', 'Carimbo de autenticidade e chaves'), ('10', 'Publicar uma versão nova'),
        ('11', 'Operação'), ('12', 'Segurança e LGPD'), ('13', 'Manutenção do código'),
        ('14', 'Solução de problemas')]) +
        dica('Este manual é para a equipe de TI. As telas, passo a passo, estão no <b>Manual de utilização</b>. '
             'O que depende de escolha da TI (servidor, proxy, backup) aparece marcado como '
             '<span class="rec">Recomendação</span>; o resto é como o sistema funciona hoje.'))

    visao = secao('1 · Visão geral', 'O que o sistema faz',
                  '<p class="lead">O SRHA substitui o formulário de papel das horas atividades. O docente declara, a '
                  'cada semestre e para cada curso em que dá aula, as horas de atividades que não são aula. A '
                  'coordenação do curso aprova ou devolve. Cada passo fica numa trilha de auditoria que não pode ser '
                  'alterada, e o relatório aprovado sai em PDF com código de autenticidade.</p>' +
                  tabela(['Perfil (no banco)', 'O que faz'], [
                      ('<b>Docente</b> <code>DOCENTE</code>', 'Preenche e envia um relatório por curso e período; '
                                                              'corrige e reenvia o devolvido.'),
                      ('<b>Coordenação</b> <code>COORDENADOR</code>', 'Avalia os relatórios do curso que coordena; '
                                                                      'acompanha as entregas.'),
                      ('<b>Secretaria acadêmica</b> <code>SECRETARIA</code>',
                       'Cadastra períodos, cursos, pessoas e vínculos, define senhas provisórias, consulta tudo e '
                       'extrai a planilha do período. Não preenche nem avalia.')], ['38%', None]) +
                  '<p>O perfil de docente e o de coordenação vêm do vínculo com o curso. O de secretaria é marcado no '
                  'cadastro da pessoa. Uma pessoa pode acumular perfis.</p>' +
                  sub('Volume e pico de uso') +
                  '<p>Base de referência: cerca de 300 docentes, 17 coordenadores e 25 cursos. O uso é baixo durante o '
                  'semestre e se concentra nos dias antes do encerramento da entrega. É esse pico que define o '
                  'dimensionamento: conexões de banco (pooler, capítulo 3) e capacidade do servidor de '
                  'aplicação.</p>' +
                  sub('Situações do relatório') +
                  codigo('RASCUNHO ──enviar──> AGUARDANDO_AVALIACAO ──aprovar──> APROVADO (final)\n'
                         '                            │        ▲\n'
                         '                     devolver│        │reenviar\n'
                         '                            ▼        │\n'
                         '                   DEVOLVIDO_PARA_AJUSTE') +
                  '<p>As transições só acontecem em <code>lib/services/workflow.ts</code>, cada uma numa transação que '
                  'valida a situação, valida quem pode, altera e grava o evento de auditoria.</p>')

    arquitetura = secao('2 · Arquitetura', 'Como as peças se ligam',
                        fluxo([('Navegador', 'Usuário', 'computador ou celular, sem instalar nada.'),
                               ('Proxy HTTPS', 'Da TI', 'certificado e domínio; repassa para a aplicação.'),
                               ('Aplicação', 'Node.js', 'Next.js: telas, regras, PDF e CSV.'),
                               ('PostgreSQL', 'Banco', 'todos os dados, com triggers de imutabilidade.')]) +
                        '<ul>'
                        '<li><b>Uma aplicação só.</b> Next.js (App Router) roda num processo Node.js (<code>next start'
                        '</code>). As telas são geradas no servidor e os formulários postam direto em Server Actions: '
                        'não há API REST. Em <code>/api</code> existem só três rotas: o Auth.js '
                        '(<code>/api/auth/*</code>), o download do PDF (<code>/api/relatorios/[id]/pdf</code>) e o da '
                        'planilha CSV (<code>/api/periodos/[id]/csv</code>).</li>'
                        '<li><b>Sem estado no servidor.</b> A sessão é um cookie assinado do Auth.js com só o id do '
                        'usuário e a versão da sessão. Perfis, vínculos e a situação "ativo" são lidos do banco a cada '
                        'requisição. Por isso mais de uma instância pode rodar atrás do mesmo proxy, desde que com as '
                        'mesmas variáveis de ambiente.</li>'
                        '<li><b>Sem arquivos.</b> Nada é gravado em disco: o PDF é gerado na hora do download, a partir '
                        'dos dados, e o "arquivo" Ano › Semestre › Curso é uma consulta com filtros.</li>'
                        '<li><b>Sem dependência de provedor.</b> O acesso a dados é só Prisma, com o driver '
                        '<code>pg</code>. Não há SDK nem recurso de nenhuma plataforma de nuvem: o sistema roda em '
                        'qualquer servidor com Node.js e qualquer PostgreSQL 16.</li>'
                        '<li><b>Saída para a internet</b> só para o login da Microsoft, quando o Entra ID estiver '
                        'ligado (<code>login.microsoftonline.com</code>).</li></ul>' +
                        sub('Tecnologias (versões fixas no package.json)') +
                        tabela(['Camada', 'Tecnologia', 'Versão'], [
                            ('Runtime', 'Node.js', '20.19+, 22.12+ ou 24+'),
                            ('Aplicação', 'Next.js (App Router, Server Actions) + React', '16.3.2 / 19.2.8'),
                            ('Linguagem', 'TypeScript', '5.9.3'),
                            ('Acesso a dados', 'Prisma + @prisma/adapter-pg + pg', '7.9.1 / 7.9.1 / 8.23.0'),
                            ('Banco', 'PostgreSQL', '16'),
                            ('Autenticação', 'Auth.js (next-auth)', '5.0.0-beta.32'),
                            ('Validação', 'zod', '4.4.3'),
                            ('PDF', '@react-pdf/renderer', '4.9.0'),
                            ('CSV', 'papaparse', '5.7.0'),
                            ('Interface', 'Tailwind CSS', '4.3.3'),
                            ('Testes', 'Jest (via next/jest)', '30.4.2')], ['22%', None, '28%']) +
                        dica('As versões não têm <code>^</code> nem <code>~</code>: instale sempre com '
                             '<code>npm ci</code>, que segue o <code>package-lock.json</code>. Atualizar dependência é '
                             'mudança de código, com teste.') +
                        junto(sub('Onde fica cada coisa no código'), tabela(['Pasta', 'Conteúdo'], [
                            ('<code>app/</code>', 'Rotas. <code>(public)</code>: login e validação; '
                                                  '<code>(private)</code>: exige sessão.'),
                            ('<code>lib/services/</code>', 'Regras de negócio (workflow, itens, importação, '
                                                           'autenticidade, extração).'),
                            ('<code>lib/auth/</code>', 'Configuração do Auth.js, guards de acesso, login por '
                                                       'senha, Entra ID.'),
                            ('<code>lib/pdf/</code>', 'Documento do PDF, fontes e imagem do cabeçalho, lidas do '
                                                      'disco.'),
                            ('<code>prisma/</code>', 'Schema, migrations versionadas e seed.'),
                            ('<code>generated/prisma/</code>', 'Client gerado pelo <code>prisma generate</code> (não '
                                                               'versionado).'),
                            ('<code>components/</code>, <code>public/</code>', 'Componentes de tela e arquivos '
                                                                               'estáticos.')], ['30%', None])))

    requisitos = secao('3 · Requisitos de infraestrutura', 'O que a TI precisa providenciar',
                       tabela(['Item', 'Requisito'], [
                           ('<b>Servidor de aplicação</b>', 'Node.js 20.19 ou mais novo (22.12+ ou 24+ também '
                                                            'servem), com npm. ' + REC + 'Linux, com o processo '
                                                            'gerenciado por systemd ou equivalente.'),
                           ('<b>Banco de dados</b>', 'PostgreSQL 16, com um banco só para o SRHA e um usuário com '
                                                     'permissão de criar tabelas, funções e triggers (as migrations '
                                                     'criam os triggers de imutabilidade).'),
                           ('<b>Duas conexões ao banco</b>', '<code>DATABASE_URL</code> para a aplicação e '
                                                             '<code>DIRECT_URL</code>, sempre direta, para as '
                                                             'migrations. Em desenvolvimento são iguais.'),
                           ('<b>Pooler de conexões</b>', REC + 'PgBouncer ou equivalente, em modo transaction, na '
                                                         '<code>DATABASE_URL</code>. É o que segura o pico antes do '
                                                         'prazo. O driver usa prepared statements sem nome, '
                                                         'compatíveis com esse modo, e abre até 10 conexões por '
                                                         'instância (padrão do <code>pg</code>).'),
                           ('<b>Domínio e HTTPS</b>', 'Um endereço público com certificado válido, servido por um '
                                                      'proxy reverso (nginx, Apache, IIS, balanceador). O cookie de '
                                                      'sessão é marcado como seguro sob HTTPS.'),
                           ('<b>Internet no build</b>', '<code>npm ci</code> baixa os pacotes do registro do npm, e o '
                                                        '<code>npm run build</code> baixa as fontes da interface '
                                                        '(Inter e IBM Plex Mono) do Google Fonts, que passam a ser '
                                                        'servidas pela própria aplicação. Em execução, as fontes do '
                                                        'PDF vêm do repositório.'),
                           ('<b>Microsoft Entra ID</b> (opcional)', 'App registration no tenant da instituição '
                                                                    '(capítulo 8) e saída HTTPS para '
                                                                    '<code>login.microsoftonline.com</code>.'),
                           ('<b>Backup</b>', REC + 'cópia diária do banco e teste de restauração (capítulo 6). Os '
                                             'dados precisam ser guardados por 5 anos.')], ['30%', None]))

    instalacao = secao('4 · Instalação', 'Do código ao sistema no ar',
                       '<p class="lead">Todos os comandos rodam na raiz do repositório. Os exemplos são para bash.</p>' +
                       sub('4.1 Dependências') +
                       codigo('npm ci') +
                       sub('4.2 Variáveis de ambiente') +
                       '<p>Defina as variáveis do capítulo 5 no ambiente do serviço, ou num arquivo <code>.env</code> '
                       'na raiz, que o Next.js lê ao subir. Nunca versione esse arquivo. Para gerar os segredos:</p>' +
                       codigo('openssl rand -base64 32    # AUTH_SECRET\n'
                              'openssl rand -base64 32    # chave do carimbo: CHAVES_CARIMBO="1:<saída>"') +
                       sub('4.3 Banco: migrations e primeira secretaria') +
                       codigo('npx prisma generate\n'
                              'DIRECT_URL="<conexão direta>" npx prisma migrate deploy\n'
                              'DATABASE_URL="<conexão direta>" \\\n'
                              '  SECRETARIA_INICIAL_EMAIL="<e-mail institucional>" \\\n'
                              '  SECRETARIA_INICIAL_SENHA="<senha provisória>" \\\n'
                              '  npx prisma db seed') +
                       '<ul><li>O <code>migrate deploy</code> aplica só as migrations que faltam. Nunca use '
                       '<code>migrate dev</code> nem <code>db push</code> em produção.</li>'
                       '<li>O seed cria só a primeira secretaria e não traz nenhum dado de exemplo. Sem '
                       '<code>SECRETARIA_INICIAL_EMAIL</code>, ele falha. A <code>SECRETARIA_INICIAL_SENHA</code> (8 a '
                       '128 caracteres) vira a senha provisória dela, trocada no primeiro acesso; só vale se ela ainda '
                       'não tiver senha. O nome vem de <code>SECRETARIA_INICIAL_NOME</code>, opcional. Rodar de novo '
                       'não duplica nada.</li>'
                       '<li>As variáveis do seed vão só na linha do comando. Não as guarde depois.</li></ul>' +
                       sub('4.4 Build e execução') +
                       codigo('npm run build                       # prisma generate + next build\n'
                              'npx next start -H 127.0.0.1 -p 3000  # ou: npm start (porta 3000, ou a da variável PORT)') +
                       dica('Rode sempre a partir da <b>raiz do repositório</b>: o PDF lê as fontes e a imagem do '
                            'cabeçalho de <code>lib/pdf/</code>, relativo à pasta de trabalho. Fora dela, o download '
                            'do PDF falha.', alerta=True) +
                       junto(sub('4.5 Serviço do sistema (exemplo com systemd)'),
                             '<p>' + REC + 'um usuário próprio, sem login, e as variáveis num arquivo legível só por '
                             'ele.</p>',
                             codigo('# /etc/systemd/system/srha.service\n'
                              '[Unit]\n'
                              'Description=SRHA\n'
                              'After=network.target\n\n'
                              '[Service]\n'
                              'User=srha\n'
                              'WorkingDirectory=/opt/srha\n'
                              'EnvironmentFile=/etc/srha/srha.env\n'
                              'ExecStart=/usr/bin/npx next start -H 127.0.0.1 -p 3000\n'
                              'Restart=always\n\n'
                              '[Install]\n'
                              'WantedBy=multi-user.target')) +
                       sub('4.6 Proxy reverso (exemplo com nginx)') +
                       codigo('server {\n'
                              '    listen 443 ssl;\n'
                              '    server_name <domínio do sistema>;\n'
                              '    ssl_certificate     <certificado>;\n'
                              '    ssl_certificate_key <chave>;\n'
                              '    client_max_body_size 2m;   # PDF anexado na validação (até 1 MB) e planilhas\n\n'
                              '    location / {\n'
                              '        proxy_pass http://127.0.0.1:3000;\n'
                              '        proxy_set_header Host              $host;\n'
                              '        proxy_set_header X-Forwarded-Host  $host;\n'
                              '        proxy_set_header X-Forwarded-Proto $scheme;\n'
                              '        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;\n'
                              '    }\n'
                              '}') +
                       dica('Atrás de proxy, a aplicação só enxerga o próprio endereço interno '
                            '(<code>http://127.0.0.1:3000</code>). Por isso a <code>AUTH_URL</code> é obrigatória: é '
                            'dela que saem o retorno do login da Microsoft e o endereço da validação impresso no PDF.') +
                       sub('4.7 Container') +
                       '<p>O repositório não traz imagem pronta. Se a TI preferir container, os passos são os mesmos '
                       'numa imagem Node.js 20.19+: <code>npm ci</code> e <code>npm run build</code> na construção da '
                       'imagem, e <code>npx next start</code> com a pasta de trabalho na raiz do código. As migrations '
                       '(4.3) rodam fora do container da aplicação, antes de cada versão.</p>' +
                       sub('4.8 Primeiro acesso') +
                       '<ol><li>Abra o endereço do sistema e entre com o e-mail e a senha do seed.</li>'
                       '<li>Escolha a senha nova (tela de primeiro acesso).</li>'
                       '<li>Cadastre, nesta ordem: período letivo, cursos (cada um com código), pessoas e vínculos, '
                       'como no Manual de utilização (Parte 3). Planilhas CSV aceleram a carga inicial.</li></ol>')

    variaveis = secao('5 · Variáveis de ambiente', 'Configuração',
                      tabela(['Variável', 'Para quê', 'Obrig.'], [
                          ('<code>DATABASE_URL</code>', 'Conexão da aplicação, pelo pooler. Formato '
                                                        '<code>postgresql://usuário:senha@host:porta/banco</code>.',
                           'Sim'),
                          ('<code>DIRECT_URL</code>', 'Conexão direta, sem pooler, usada só pelo <code>prisma '
                                                      'migrate</code>. Não precisa estar no serviço.',
                           'Nas migrations'),
                          ('<code>AUTH_SECRET</code>', 'Assina o cookie de sessão. <code>openssl rand -base64 32</code>, '
                                                       'um por ambiente. Trocá-la desconecta todo mundo.', 'Sim'),
                          ('<code>AUTH_URL</code>', 'Endereço público, como <code>https://&lt;domínio&gt;</code>. '
                                                    'Usada pelo login da Microsoft e pelo endereço da validação '
                                                    'impresso no PDF. Com ela, o Auth.js também passa a confiar no '
                                                    'endereço.', 'Sim'),
                          ('<code>AUTH_TRUST_HOST</code>', '<code>true</code>. Sem <code>AUTH_URL</code>, o Auth.js '
                                                           'recusa o login fora da hospedagem que ele reconhece '
                                                           '(<code>UntrustedHost</code>). Com ela, é redundante, mas '
                                                           'não atrapalha.', 'Recom.'),
                          ('<code>CHAVES_CARIMBO</code>', 'Chaves do código de autenticidade: '
                                                          '<code>"1:&lt;base64&gt;"</code>, mais versões separadas '
                                                          'por vírgula. Cada chave com ao menos 32 bytes. Sem ela, '
                                                          'o PDF não é emitido (capítulo 9).', 'Sim'),
                          ('<code>AUTH_MICROSOFT_ENTRA_ID_ID</code>', 'Application (client) ID do App registration.',
                           'Entra ID'),
                          ('<code>AUTH_MICROSOFT_ENTRA_ID_SECRET</code>', 'Client secret do App registration.',
                           'Entra ID'),
                          ('<code>AUTH_MICROSOFT_ENTRA_ID_ISSUER</code>', '<code>https://login.microsoftonline.com/'
                                                                          '&lt;id do tenant&gt;/v2.0</code>.',
                           'Entra ID'),
                          ('<code>SECRETARIA_INICIAL_EMAIL</code>, <code>_NOME</code>, <code>_SENHA</code>',
                           'Só para o seed (4.3). Não deixe no serviço.', 'No seed'),
                          ('<code>PORT</code>', 'Porta do <code>next start</code>, se não for passada com '
                                                '<code>-p</code>. Padrão 3000.', 'Não')], ['33%', None, '13%']) +
                      dica('As três variáveis do Entra ID vão <b>juntas ou nenhuma</b>. Sem elas, o login é só por '
                           'e-mail e senha e o botão da Microsoft não aparece. Pela metade, ou com emissor genérico '
                           '(<code>common</code>, <code>organizations</code>, <code>consumers</code>), a aplicação '
                           'não sobe: é erro de implantação, mostrado na hora.') +
                      dica('<b>Segredos</b> (<code>AUTH_SECRET</code>, <code>CHAVES_CARIMBO</code>, senha do banco, '
                           'client secret) nunca vão para o repositório. O <code>.env.example</code> traz só as '
                           'chaves, vazias.', alerta=True))

    banco = secao('6 · Banco de dados', 'Modelo, migrations, imutabilidade e backup',
                  tabela(['Tabela', 'O que guarda'], [
                      ('<code>Usuario</code>', 'Nome, e-mail (único, em minúsculas), <code>entraOid</code>, ativo, '
                                               'hash da senha, tentativas e bloqueio, versão da sessão.'),
                      ('<code>UsuarioPerfil</code>', 'Perfis da pessoa (<code>DOCENTE</code>, <code>COORDENADOR'
                                                     '</code>, <code>SECRETARIA</code>).'),
                      ('<code>DefinicaoSenha</code>', 'Registro de cada senha provisória: para quem, por quem e '
                                                      'quando. Só inclusão.'),
                      ('<code>Curso</code>', 'Código (único, maiúsculas), nome, ativo.'),
                      ('<code>PeriodoLetivo</code>', 'Ano, semestre (únicos juntos), abertura e encerramento da '
                                                     'entrega.'),
                      ('<code>VinculoDocenteCurso</code>', 'Quem dá aula em qual curso, em qual período.'),
                      ('<code>VinculoCoordenadorCurso</code>', 'Quem coordena cada curso. A ordem de cadastro decide '
                                                               'quem avalia.'),
                      ('<code>TipoAtividade</code>', 'Lista fixa de tipos, gravada por migration.'),
                      ('<code>Relatorio</code>', 'Um por docente, curso e período: situação e carga horária total '
                                                 '(sempre a soma dos itens).'),
                      ('<code>ItemAtividade</code>', 'Tipo, dia da semana, horário (<code>14:00–17:00</code>), horas, '
                                                     'descrição.'),
                      ('<code>EventoAuditoria</code>', 'Trilha: criação, envio, devolução (com justificativa) e '
                                                       'aprovação, com autor e horário. Só inclusão.')],
                         ['32%', None]) +
                  '<ul><li>Chaves primárias sequenciais (inteiras). Datas gravadas em UTC e mostradas no horário de '
                  'São Paulo.</li>'
                  '<li>O relatório só nasce quando o docente o começa. "Não iniciado" é a diferença entre os vínculos '
                  'do período e os relatórios existentes, não uma linha da tabela.</li>'
                  '<li>Curso, pessoa e tipo de atividade não se excluem: inativam. O histórico continua ligado a '
                  'eles.</li></ul>' +
                  sub('Imutabilidade (garantida pelo próprio PostgreSQL)') +
                  '<p>Triggers recusam, com erro, qualquer <code>UPDATE</code> ou <code>DELETE</code> em relatório '
                  'aprovado e em <code>EventoAuditoria</code> e <code>DefinicaoSenha</code>, e qualquer inclusão, '
                  'alteração ou remoção de item de relatório aprovado. Vale para a aplicação e para quem acessar o '
                  'banco direto. É o que sustenta a retenção de 5 anos e a validade dos PDFs.</p>' +
                  sub('Migrations') +
                  tabela(['Migration', 'O que faz'], [
                      ('<code>20260826201200_init</code>', 'Estrutura inicial.'),
                      ('<code>..._renomear_perfil_administrador_para_secretaria</code>', 'Perfil SECRETARIA.'),
                      ('<code>..._remover_avaliador_alternativo</code>', 'Avaliação pela primeira coordenação '
                                                                         'ativa.'),
                      ('<code>..._imutabilidade_aprovado_e_auditoria</code>', 'Triggers de imutabilidade.'),
                      ('<code>..._tipos_atividade_fixos</code>', 'Lista fixa de tipos de atividade.'),
                      ('<code>..._login_manual_senha</code>, <code>..._protecoes_login</code>', 'Login por senha, '
                                                                                                'bloqueio por '
                                                                                                'tentativas.'),
                      ('<code>..._rastro_senha_provisoria</code>', 'Registro imutável de senhas provisórias.'),
                      ('<code>20261119140000_codigo_curso</code>', 'Código do curso, com regra de formato.')],
                         ['55%', None]) +
                  '<p>Toda mudança de schema é uma migration nova, versionada em <code>prisma/migrations</code>. '
                  'Migration já aplicada não se edita: o Prisma confere o checksum.</p>' +
                  sub('Backup e restauração') +
                  '<p>' + REC + 'cópia diária com <code>pg_dump</code> no formato custom e teste periódico de '
                  'restauração num banco vazio:</p>' +
                  codigo('pg_dump -Fc -d "<conexão direta>" -f srha-AAAA-MM-DD.dump\n'
                         'pg_restore -d "<conexão de um banco vazio>" srha-AAAA-MM-DD.dump') +
                  '<p>A restauração funciona com os triggers porque o <code>pg_dump</code> grava os dados antes de '
                  'recriá-los. Restaurar é a única forma de voltar dados: não há exclusão de relatório aprovado nem '
                  'da trilha, por nenhum caminho.</p>')

    autenticacao = secao('7 · Autenticação e perfis', 'Quem entra e o que pode',
                         '<p class="lead">Autenticação e autorização são separadas: o login responde "quem é"; o banco '
                         'responde "o que pode". Perfis, cursos e vínculos são cadastro interno da secretaria.</p>' +
                         sub('Formas de entrar') +
                         '<ul><li><b>E-mail e senha</b> (sempre disponível): <code>Credentials</code> do próprio '
                         'Auth.js. Não há autocadastro: só a secretaria define senha, sempre provisória, e a pessoa '
                         'troca no primeiro acesso. Continua valendo depois do Entra ID.</li>'
                         '<li><b>Microsoft Entra ID</b> (opcional, capítulo 8): conta institucional.</li>'
                         '<li>Nos dois casos, quem não tem cadastro ativo é recusado. Nenhum usuário é criado '
                         'automaticamente.</li></ul>' +
                         sub('Proteções do login por senha') +
                         tabela(['Proteção', 'Como funciona'], [
                             ('Bloqueio', '5 tentativas erradas bloqueiam o acesso por senha da conta por 15 minutos. '
                                          'A tentativa é reservada numa instrução SQL só, antes de conferir, e '
                                          'rajadas paralelas não passam do limite. Uma senha provisória nova '
                                          'desbloqueia.'),
                             ('Resposta igual', 'E-mail inexistente, conta sem senha, bloqueada ou senha errada: '
                                                'mesma mensagem e mesmo tempo de resposta.'),
                             ('Hash', '<code>scrypt</code> (N=2<sup>14</sup>, r=8, p=5), com os parâmetros gravados no '
                                      'hash. Senha de 8 a 128 caracteres, normalizada em NFC.'),
                             ('Rastro', 'Toda senha provisória fica registrada (para quem, por quem, quando), visível '
                                        'na tela de usuários.'),
                             ('Troca obrigatória', 'Com senha provisória, a pessoa só acessa a tela de troca, em tela, '
                                                   'ação e download.')], ['24%', None]) +
                         sub('Sessão') +
                         '<ul><li>Cookie assinado (JWT do Auth.js) com só o id do usuário e a versão da sessão. Vale '
                         '30 dias sem uso, o padrão do Auth.js; não há expiração por inatividade nesta versão.</li>'
                         '<li>A cada requisição, o sistema relê o usuário: inativado pela secretaria, perde o acesso '
                         'na hora. Toda troca de senha incrementa a versão e derruba as sessões abertas antes.</li></ul>' +
                         sub('Autorização') +
                         '<p>Conferida no servidor, na primeira linha de cada tela, Server Action e download '
                         '(<code>lib/auth/guards.ts</code>). Esconder botão não é controle de acesso.</p>' +
                         tabela(['Perfil', 'Acesso aos relatórios'], [
                             ('Docente (autor)', 'Lê sempre; edita no rascunho e no devolvido, dentro do prazo.'),
                             ('Coordenação', 'Lê os do curso a partir do primeiro envio; só o avaliador aprova ou '
                                             'devolve.'),
                             ('Secretaria', 'Lê todos, inclusive rascunho; não edita nem avalia.')], ['26%', None]))

    entra = secao('8 · Microsoft Entra ID', 'Login com a conta institucional',
                  '<p class="lead">Opcional. Até o App registration ficar pronto, o acesso é só por e-mail e senha. '
                  'Depois, os dois convivem.</p>' +
                  sub('App registration (no portal do Entra ID)') +
                  '<ol><li>Registre um aplicativo no tenant dos <b>funcionários</b> da instituição (domínio '
                  '<code>baraodemaua.br</code>), não no dos alunos (<code>baraodemaua.edu.br</code>).</li>'
                  '<li>Plataforma <b>Web</b>, com a URI de redirecionamento:</li></ol>' +
                  codigo('https://<domínio do sistema>/api/auth/callback/microsoft-entra-id') +
                  '<ol start="3"><li>Crie um client secret e anote a data de expiração dele.</li>'
                  '<li>Preencha, juntas, <code>AUTH_MICROSOFT_ENTRA_ID_ID</code>, <code>_SECRET</code> e '
                  '<code>_ISSUER</code> (<code>https://login.microsoftonline.com/&lt;id do tenant&gt;/v2.0</code>) '
                  'e reinicie a aplicação. O botão <b>Entrar com a conta institucional</b> aparece na tela de '
                  'entrada.</li></ol>' +
                  dica('A URI de redirecionamento sai da <code>AUTH_URL</code>. Se ela não estiver definida, o '
                       'sistema manda à Microsoft o endereço interno, e o login falha com erro de URI de '
                       'redirecionamento.') +
                  sub('Como o sistema reconhece a pessoa') +
                  '<ol><li>O token precisa ser do tenant configurado no emissor (<code>tid</code>).</li>'
                  '<li>Busca o usuário pelo <code>oid</code> da Microsoft; se não achar, pelo e-mail.</li>'
                  '<li>Achou pelo e-mail e o <code>oid</code> está vazio: grava o <code>oid</code>. Daí em diante a '
                  'busca é por ele, e mudar o e-mail não desliga a pessoa do histórico.</li>'
                  '<li>Achou pelo e-mail, mas com outro <code>oid</code> gravado: nega (endereço reaproveitado por '
                  'outra pessoa).</li>'
                  '<li>Não achou: nega. Quem tem conta institucional mas não tem cadastro não entra.</li></ol>' +
                  dica('<b>Decisão em aberto, antes de ligar o Entra ID:</b> hoje a secretaria consegue definir senha '
                       'provisória para qualquer conta, inclusive as que entram pela Microsoft. Decida se essas contas '
                       'devem continuar podendo ter senha.'))

    carimbo = secao('9 · Carimbo de autenticidade e chaves', 'O código impresso no PDF',
                    '<ul><li>Todo PDF de relatório aprovado sai com um código de autenticidade: no quadro de '
                    'validação, no rodapé de cada página e nos metadados do arquivo (campo Keywords, prefixo '
                    '<code>SRHA-AUTENTICIDADE:</code>).</li>'
                    '<li>O código é um HMAC-SHA256 do id do relatório e do instante da aprovação, com uma chave que só '
                    'o servidor conhece. Nada é gravado: conferir é recalcular e comparar. Toda via do mesmo relatório '
                    'sai com o mesmo código.</li>'
                    '<li>A tela pública <code>/validar</code> aceita o PDF (lê o código dos metadados) ou o código '
                    'digitado, e mostra só o resumo: docente, curso, período, total de horas e aprovação. Sem e-mail, '
                    'itens nem trilha.</li>'
                    '<li>O endereço da validação impresso no PDF é a <code>AUTH_URL</code> + <code>/validar</code>.</li>'
                    '</ul>' +
                    sub('Formato e troca de chave') +
                    codigo('CHAVES_CARIMBO="1:<base64 de 32 bytes>"\n'
                           '# trocar de chave: acrescente uma versão, sem tirar a antiga\n'
                           'CHAVES_CARIMBO="1:<chave atual>,2:<chave nova>"') +
                    '<p>A chave de maior versão assina os PDFs novos, e todas conferem. A versão vai dentro do '
                    'código.</p>' +
                    dica('<b>Nunca remova nem altere uma versão em uso.</b> Todo papel impresso com ela passaria a dar '
                         'como inválido, e os relatórios valem por 5 anos. Guarde cópia das chaves fora do servidor, '
                         'junto com o backup.', alerta=True) +
                    '<p>Sem <code>CHAVES_CARIMBO</code> o download do PDF falha, de propósito: uma via sem carimbo não '
                    'teria como ser conferida depois.</p>')

    versao = secao('10 · Publicar uma versão nova', 'Ordem de publicação',
                   '<ol><li>Faça o backup do banco (capítulo 6).</li>'
                   '<li>Atualize o código no servidor e rode <code>npm ci</code>.</li>'
                   '<li>Se a versão trouxer pasta nova em <code>prisma/migrations</code>, aplique as migrations '
                   '<b>antes</b> de subir o código novo:</li></ol>' +
                   codigo('DIRECT_URL="<conexão direta>" npx prisma migrate deploy') +
                   '<ol start="4"><li><code>npm run build</code>.</li>'
                   '<li>Reinicie o serviço (<code>systemctl restart srha</code>, no exemplo do capítulo 4).</li>'
                   '<li>Confira: a tela de entrada abre, e um PDF de relatório aprovado baixa.</li></ol>' +
                   dica('Se uma migration falhar, <b>não</b> a resolva apontando a <code>DATABASE_URL</code> para a '
                        'conexão direta, nem com <code>db push</code>. Leia o erro, corrija a causa e rode o '
                        '<code>migrate deploy</code> de novo.', alerta=True))

    operacao = secao('11 · Operação', 'Rotinas do dia a dia',
                     tabela(['Quando', 'O que fazer'], [
                         ('<b>Primeira vez</b>', 'Seed (4.3), troca da senha da secretaria, cadastro: período, '
                                                 'cursos, pessoas, vínculos.'),
                         ('<b>Cada semestre</b>', 'A secretaria cadastra o período novo; a renovação traz os docentes '
                                                  'do período anterior para conferir. Coordenação não depende de '
                                                  'período.'),
                         ('<b>Prazo</b>', 'Encerramento estendido pela secretaria, na tela de períodos. Devolvido '
                                          'ganha até 7 dias depois da devolução.'),
                         ('<b>Pessoa saiu</b>', 'Inativar, nunca excluir. Perde o acesso na hora; o histórico '
                                                'fica.'),
                         ('<b>Esqueceu a senha</b>', 'A secretaria define uma provisória. A TI não precisa entrar no '
                                                     'banco.'),
                         ('<b>Fim do período</b>', 'Extração CSV na tela de acompanhamento (só secretaria): uma linha '
                                                   'por item, com curso, docente, situação, horário, horas e datas. '
                                                   'Separador <code>;</code> e UTF-8 com BOM, para o Excel em '
                                                   'português; relatório sem item não gera linha.')],
                            ['26%', None]) +
                     sub('Logs e monitoramento') +
                     '<ul><li>A aplicação não grava log próprio: o que o Next.js escreve sai na saída padrão e de erro '
                     'do processo (no systemd, <code>journalctl -u srha</code>).</li>'
                     '<li>' + REC + 'monitorar a tela de entrada (<code>GET /login</code>, resposta 200) e o banco '
                     '(conexões em uso, principalmente nos dias antes do prazo).</li>'
                     '<li>As ações de negócio ficam na trilha de auditoria, no banco, e cada senha provisória em '
                     '<code>DefinicaoSenha</code>.</li></ul>')

    seguranca = secao('12 · Segurança e LGPD', 'Proteções existentes e cuidados',
                      tabela(['Tema', 'Como está'], [
                          ('Transporte', 'HTTPS no proxy. Sob HTTPS, o cookie de sessão sai com o prefixo '
                                         '<code>__Secure-</code>, <code>HttpOnly</code> e <code>Secure</code>.'),
                          ('Cabeçalhos', 'Toda página sai com <code>X-Frame-Options: DENY</code> e '
                                         '<code>Content-Security-Policy: frame-ancestors \'none\'</code>, contra '
                                         'clickjacking.'),
                          ('Acesso', 'Autorização no servidor em toda tela, ação e download, por perfil e por '
                                     'vínculo com o curso.'),
                          ('Senhas', 'Só o hash <code>scrypt</code>. Ninguém, nem a secretaria, vê a senha escolhida '
                                     'pela pessoa.'),
                          ('Dados pessoais', 'Nome, e-mail institucional e, com o Entra ID, o identificador da conta '
                                             'Microsoft. A tela pública de validação mostra só o resumo do relatório, '
                                             'sem e-mail.'),
                          ('Retenção', 'Relatório aprovado, trilha e registro de senhas não se apagam (triggers). '
                                       'Guarda de 5 anos.'),
                          ('Segredos', 'Só em variável de ambiente. Rotação da <code>AUTH_SECRET</code> desconecta '
                                       'todos; a das chaves do carimbo é por versão nova (capítulo 9).')],
                             ['22%', None]) +
                      sub('O que nunca fazer') +
                      '<ul><li>Remover ou alterar uma versão de <code>CHAVES_CARIMBO</code> em uso.</li>'
                      '<li>Desligar os triggers ou editar dados direto no banco para "corrigir" um relatório '
                      'aprovado.</li>'
                      '<li>Usar <code>prisma db push</code> ou <code>migrate dev</code> em produção.</li>'
                      '<li>Apontar a <code>DATABASE_URL</code> para a conexão direta para contornar erro de '
                      'migration.</li>'
                      '<li>Usar emissor genérico (<code>common</code>, <code>organizations</code>) no Entra ID.</li>'
                      '<li>Versionar <code>.env</code> ou guardar as variáveis do seed depois de usá-las.</li></ul>')

    manutencao = secao('13 · Manutenção do código', 'Ambiente de desenvolvimento e testes',
                       '<p class="lead">O README do repositório tem o passo a passo completo. Em resumo:</p>' +
                       codigo('docker compose up -d                 # PostgreSQL 16 no container srha-db, porta 5433\n'
                              'docker exec srha-db psql -U srha -c "CREATE DATABASE srha_test;"\n'
                              'npm ci\n'
                              'npx prisma generate && npx prisma migrate dev\n'
                              'SECRETARIA_INICIAL_EMAIL="voce@exemplo.com" SECRETARIA_INICIAL_SENHA="<senha>" \\\n'
                              '  npx prisma db seed\n'
                              'npm run dev                          # http://localhost:3000') +
                       sub('Verificação antes de publicar') +
                       codigo('npm run lint\n'
                              'npx next typegen && npx tsc --noEmit\n'
                              'npm test        # Jest, contra o banco srha_test (.env.test)\n'
                              'npm run build') +
                       '<ul><li>Os testes ficam em <code>lib/services/__tests__/</code> e rodam sem tela nem '
                       'navegador. O nome do banco de testes precisa conter <code>srha_test</code>, porque cada suíte '
                       'apaga os dados antes de rodar.</li>'
                       '<li>As regras de negócio moram em <code>lib/services/</code>; as Server Actions só validam '
                       '(zod), chamam o serviço e revalidam a tela.</li>'
                       '<li>Não há login falso nem dados de exemplo no repositório: em desenvolvimento, o caminho é o '
                       'mesmo de produção (seed da secretaria e cadastro pelas telas).</li></ul>')

    problemas = secao('14 · Solução de problemas', 'Sintoma, causa e solução',
                      tabela(['Sintoma', 'Causa e solução'], [
                          ('Login recusado com <code>UntrustedHost</code>', 'Falta <code>AUTH_URL</code> (ou '
                                                                           '<code>AUTH_TRUST_HOST=true</code>).'),
                          ('PDF mostra <code>localhost</code> no endereço da validação', 'Falta <code>AUTH_URL</code>. '
                                                                                         'Defina e reinicie; o PDF é '
                                                                                         'gerado de novo a cada '
                                                                                         'download.'),
                          ('Microsoft recusa a URI de redirecionamento', '<code>AUTH_URL</code> ausente ou diferente '
                                                                         'do domínio cadastrado no App '
                                                                         'registration.'),
                          ('A aplicação não sobe: "Entra ID configurado pela metade"', 'Defina as três variáveis do '
                                                                                       'Entra ID, ou nenhuma.'),
                          ('A aplicação não sobe: emissor do tenant', 'O <code>_ISSUER</code> precisa ser '
                                                                      '<code>https://login.microsoftonline.com/'
                                                                      '&lt;id&gt;/v2.0</code>.'),
                          ('"Sua conta Microsoft não tem acesso ao sistema."', 'A pessoa não tem cadastro ativo, ou o '
                                                                              'e-mail já está ligado a outra conta '
                                                                              'Microsoft.'),
                          ('Download do PDF falha', '<code>CHAVES_CARIMBO</code> vazia ou inválida, ou o processo não '
                                                    'roda na raiz do repositório (fontes em <code>lib/pdf/</code>).'),
                          ('<code>Cannot find module \'../generated/prisma/...\'</code>', 'Client não gerado: '
                                                                                         '<code>npx prisma '
                                                                                         'generate</code> (o '
                                                                                         '<code>npm run build</code> '
                                                                                         'já roda).'),
                          ('Migration falha ou fica presa', 'Rodou pela conexão do pooler: use a '
                                                            '<code>DIRECT_URL</code>, direta.'),
                          ('Seed falha pedindo <code>SECRETARIA_INICIAL_EMAIL</code>', 'Obrigatória: passe na linha '
                                                                                       'do comando.'),
                          ('Ninguém entra depois do seed', 'O seed rodou sem <code>SECRETARIA_INICIAL_SENHA</code>. '
                                                           'Rode de novo com ela: só vale se a secretaria ainda não '
                                                           'tiver senha.'),
                          ('Erro "... é imutável (RNF09)" no banco', 'Tentativa de alterar relatório aprovado, item '
                                                                     'dele, trilha ou registro de senha. É o '
                                                                     'esperado.'),
                          ('<code>npm run build</code> falha baixando fontes', 'Sem acesso ao Google Fonts no build: '
                                                                              'libere a saída HTTPS durante o '
                                                                              'build.'),
                          ('Docente não consegue começar ou enviar', 'Fora da janela do período: a secretaria ajusta '
                                                                     'as datas.'),
                          ('Envio recusado: "Nenhum coordenador ativo..."', 'O curso não tem coordenação ativa '
                                                                            'vinculada.'),
                          ('Todos foram desconectados', 'A <code>AUTH_SECRET</code> mudou.')], ['40%', None], 'duv'))

    estilo = ESTILO if TEMA == 'classico' else ESTILO_EDITORIAL
    return ''.join([estilo, abertura, indice, visao, arquitetura, requisitos, instalacao, variaveis, banco,
                    autenticacao, entra, carimbo, versao, operacao, seguranca, manutencao, problemas])


if __name__ == '__main__':
    pdf = gerar(cfg, corpo())
    print(pdf, '-', paginas(pdf), 'páginas')
