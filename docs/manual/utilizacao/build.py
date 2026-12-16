#!/usr/bin/env python3
"""Gera o manual de utilização do SRHA (PDF).

Uso: python3 docs/manual/utilizacao/build.py                    tema editorial (manual-de-utilizacao-srha-novo.pdf)
     python3 docs/manual/utilizacao/build.py --tema classico    tema original (manual-de-utilizacao-srha.pdf)
Lê as capturas em imagens/ (refeitas pelo capturas.json), recorta e numera os pontos, monta o HTML e o PDF. O
conteúdo é o mesmo nos dois temas; muda só a apresentação.
"""
import os
import sys

sys.path.insert(0, os.path.expanduser('~/.claude/skills/criar-manual/scripts'))
from manual_lib import (Anotador, Config, capa, dica, fig, fluxo, gerar, leg, paginas, parte, passo, secao,  # noqa: E402
                        sumario_auto, tabela)

AQUI = os.path.dirname(os.path.abspath(__file__))
TEMA = sys.argv[sys.argv.index('--tema') + 1] if '--tema' in sys.argv else 'editorial'
BASE = dict(pasta=AQUI, titulo='Manual de utilização', sistema='SRHA', versao='1.0', data='dezembro de 2026',
            cliente='Centro Universitário Barão de Mauá', logo_cliente='../../../public/logo-barao.png',
            cor='#00679e', orientacao='paisagem')
if TEMA == 'classico':
    cfg = Config(**BASE, tema='classico', fonte="'Inter', 'Noto Sans', 'DejaVu Sans', sans-serif")
else:
    # IBM Plex, as mesmas fontes do PDF oficial do SRHA (lib/pdf/fontes).
    cfg = Config(**BASE, tema='editorial', arquivo='manual-de-utilizacao-srha-novo.pdf', html='manual-novo.html',
                 fonte="'IBM Plex Sans', 'Noto Sans', sans-serif", fonte_titulo="'IBM Plex Serif', 'Noto Serif', serif",
                 fonte_mono="'IBM Plex Mono', 'DejaVu Sans Mono', monospace")
A = Anotador(cfg)
W = 1440

FONTES = '''<style>
@font-face { font-family: 'IBM Plex Sans'; src: url('../../../lib/pdf/fontes/IBMPlexSans-Regular.woff'); font-weight: 400; }
@font-face { font-family: 'IBM Plex Sans'; src: url('../../../lib/pdf/fontes/IBMPlexSans-SemiBold.woff'); font-weight: 600; }
@font-face { font-family: 'IBM Plex Serif'; src: url('../../../lib/pdf/fontes/IBMPlexSerif-SemiBold.woff'); font-weight: 600; }
@font-face { font-family: 'IBM Plex Mono'; src: url('../../../lib/pdf/fontes/IBMPlexMono-Medium.woff'); font-weight: 500; }
</style>'''

# Editorial: chave à esquerda, figura à direita; "estreita" é para modal (captura de 512 px de largura).
ESTILO_EDITORIAL = FONTES + '''<style>
.lado { grid-template-columns: 1fr 164mm; gap: 8mm; }
.lado .fig { --maxh: 136mm; }
.lado > div .fig { --maxh: 60mm; }
.lado.estreita { grid-template-columns: 1fr 100mm; }
.dois .fig { --maxh: 86mm; }
.s-nao { background: #f3f4f6; color: #6b7280; }
</style>'''

# Clássico: figura à esquerda, legenda à direita.
ESTILO = '''<style>
.lado { grid-template-columns: 182mm 1fr; gap: 7mm; }
.lado .fig { --maxh: 150mm; }
.lado.estreita { grid-template-columns: 105mm 1fr; }
.lado .leg { margin-top: 1mm; }
.dois .fig { --maxh: 92mm; }
.sit { white-space: nowrap; }
.s-nao { background: #f3f4f6; color: #6b7280; }
</style>'''


def lado(figura, legenda, texto='', classe='media', estreita=False):
    return '<div class="lado%s">%s<div>%s%s</div></div>' % (' estreita' if estreita else '', fig(figura, classe),
                                                            legenda, texto)


def sit(rotulo, tipo):
    return '<span class="sit %s">%s</span>' % (tipo, rotulo)


NAO, RASC, AGU, DEV, APR = (sit('Não iniciado', 's-nao'), sit('Rascunho', 's-ag'), sit('Aguardando avaliação', 's-ep'),
                            sit('Devolvido para ajuste', 's-nx'), sit('Aprovado', 's-ex'))

# ---------- Figuras (coordenadas na captura original) ----------
F = {}
F['login'] = A.montar('login', 'c01', [(700, 100, 1390, 800)],
                      [(1, 794, 354), (2, 794, 440), (3, 794, 516), (4, 794, 641), (5, 1162, 721)], raio=15)
F['troca'] = A.montar('troca', 'c02', [(430, 40, 1010, 700)],
                      [(6, 470, 398), (7, 470, 483), (8, 470, 559), (9, 800, 622)], raio=15)
F['home'] = A.montar('home', 'c05', None,
                     [(1, 332, 35), (2, 1005, 162), (3, 560, 366), (4, 450, 519), (5, 1182, 519), (6, 730, 795),
                      (7, 490, 908)])
F['form'] = A.montar('form', 'c06', [(0, 195, W, 1200)],
                     [(1, 822, 244), (2, 495, 306), (3, 222, 690), (4, 520, 690), (5, 612, 690), (6, 873, 690),
                      (7, 902, 757), (8, 255, 774), (9, 645, 937), (10, 720, 1030), (11, 556, 1134), (12, 848, 1092),
                      (13, 1275, 246)])
F['enviado'] = A.montar('enviado', 'c07', [(0, 195, W, 960)], [(1, 700, 244), (2, 222, 437), (3, 1212, 339)])
F['devolvido'] = A.montar('devolvido', 'c08', [(0, 195, W, 900)],
                          [(1, 746, 244), (2, 490, 306), (3, 425, 395), (4, 1245, 359)])
F['arquivo'] = A.montar('arquivo', 'c09', [(0, 160, W, 830)],
                        [(1, 1225, 317), (2, 885, 369), (3, 255, 480), (4, 1230, 549)])
F['pdf'] = A.montar('pdf', 'c10', [(0, 20, 910, 986), (0, 1008, 910, 1287)],
                    [(1, 540, 184), (2, 290, 362), (3, 285, 785), (4, 425, 972), (5, 265, 1060), (6, 588, 1237)],
                    raio=14)
F['menu'] = A.montar('menu', 'c03', [(760, 0, W, 340)], [(1, 1205, 35), (2, 1272, 233), (3, 1200, 294)], raio=15)
F['senha'] = A.montar('senha', 'c04', [(0, 160, 900, 680)], [(4, 541, 384), (5, 541, 470), (6, 541, 555), (7, 230, 623)],
                      raio=15)

F['fila'] = A.montar('fila', 'c11', [(0, 90, W, 730)],
                     [(1, 300, 179), (2, 1077, 258), (3, 478, 310), (4, 290, 383), (5, 1115, 490), (6, 1265, 490)])
F['avaliar'] = A.montar('avaliar', 'c12', [(0, 195, W, 620), (0, 1385, W, 1580)],
                        [(1, 700, 244), (2, 222, 437), (3, 1232, 246), (4, 195, 1432), (5, 395, 1512)])
F['devolver'] = A.montar('devolver', 'c13', [(0, 400, 940, 880)], [(1, 363, 631), (2, 308, 800)], raio=15)
F['aprovado'] = A.montar('aprovado', 'c14', [(0, 90, W, 620)], [(1, 712, 271), (2, 1115, 339)])
F['acomp'] = A.montar('acomp', 'c15', [(0, 90, W, 530)],
                      [(1, 1128, 218), (2, 857, 318), (3, 440, 439), (4, 1240, 439), (5, 610, 503)])
F['lista'] = A.montar('lista', 'c16', None, [(1, 445, 238), (2, 425, 370)], raio=13)
F['arq_coord'] = A.montar('arq_coord', 'c17', [(0, 290, W, 900)],
                          [(1, 885, 369), (2, 1030, 444), (3, 852, 802), (4, 1255, 549)])

F['sec'] = A.montar('sec', 'c18', None, [(1, 272, 251), (2, 1192, 240), (3, 205, 411), (4, 895, 411)])
F['periodos'] = A.montar('periodos', 'c19', [(0, 90, W, 700)],
                         [(1, 1137, 218), (2, 955, 318), (3, 1090, 439), (4, 1335, 439)])
F['novo_periodo'] = A.montar('novo_periodo', 'c20', None, [(1, 72, 241), (2, 345, 241), (3, 225, 327), (4, 250, 412)],
                             raio=13)
F['renovar'] = A.montar('renovar', 'c21', None, [(1, 140, 168), (2, 240, 309), (3, 200, 358)], raio=13)
F['cursos'] = A.montar('cursos', 'c22', [(0, 90, W, 900)],
                       [(1, 964, 218), (2, 1265, 258), (3, 1372, 318), (4, 125, 439), (5, 660, 439), (6, 1080, 439)])
F['novo_curso'] = A.montar('novo_curso', 'c23', None, [(1, 230, 135), (2, 175, 270), (3, 160, 370)], raio=13)
F['usuarios'] = A.montar('usuarios', 'c24', [(0, 90, W, 900)],
                         [(1, 964, 218), (2, 1265, 258), (3, 1305, 318), (4, 285, 370), (5, 880, 491), (6, 1265, 435),
                          (7, 1313, 435), (8, 1360, 435)])
F['novo_usuario'] = A.montar('novo_usuario', 'c25', None, [(1, 82, 193), (2, 165, 278), (3, 170, 378), (4, 232, 436)],
                             raio=13)
F['senha_prov'] = A.montar('senha_prov', 'c26', None, [(1, 197, 266), (2, 312, 304)], raio=13)
F['vinc_pessoa'] = A.montar('vinc_pessoa', 'c27', None, [(1, 125, 193), (2, 95, 286), (3, 432, 328), (4, 245, 431)],
                            raio=13)
F['acrescentar'] = A.montar('acrescentar', 'c28', None, [(5, 80, 193), (6, 86, 279), (7, 104, 364), (8, 270, 487)],
                            raio=13)
F['importar'] = A.montar('importar', 'c29', None, [(1, 428, 292), (2, 240, 655), (3, 448, 817)], raio=13)
F['vinculos'] = A.montar('vinculos', 'c30', [(0, 90, W, 900)],
                         [(1, 355, 318), (2, 740, 382), (3, 1085, 459), (4, 1335, 593)])
F['vincular'] = A.montar('vincular', 'c31', None, [(1, 88, 135), (2, 105, 222), (3, 105, 307)], raio=13)
F['coord'] = A.montar('coord', 'c32', [(0, 280, W, 900)], [(1, 355, 318), (2, 1288, 348), (3, 195, 765), (4, 1335, 593)])
F['acomp_sec'] = A.montar('acomp_sec', 'c33', [(0, 90, W, 900)],
                          [(1, 970, 218), (2, 1296, 258), (3, 855, 318), (4, 430, 784)])
F['nao_iniciados'] = A.montar('nao_iniciados', 'c34', None, [(5, 205, 228)], raio=13)
F['rel_sec'] = A.montar('rel_sec', 'c35', [(0, 195, W, 900)], [(1, 425, 395), (2, 1232, 246)])

F['validar'] = A.montar('validar', 'c36', [(380, 40, 1060, 720)], [(1, 420, 377), (2, 420, 507), (3, 420, 619)], raio=15)
F['valido'] = A.montar('valido', 'c37', [(380, 640, 1060, 1200)], [(4, 657, 704), (5, 900, 880)], raio=15)
F['invalido'] = A.montar('invalido', 'c38', [(380, 640, 1060, 850)], [(6, 705, 704)], raio=15)


# ---------- Texto ----------
def corpo():
    abertura = capa(cfg, 'Como declarar, avaliar e administrar as horas atividades do semestre.',
                    destaques=[('Docente', 'Preenche o relatório de cada curso, envia e acompanha a avaliação.'),
                               ('Coordenação', 'Aprova ou devolve os relatórios do curso e acompanha as entregas.'),
                               ('Secretaria acadêmica', 'Cadastra períodos, cursos, pessoas e vínculos, e consulta '
                                                        'tudo.')])

    visao = secao('Antes de começar', 'Como o SRHA funciona',
                  '<p class="lead">O SRHA substitui o formulário de papel das horas atividades: as horas do semestre '
                  'que não são aula. Cada docente declara, curso por curso, o que fez. A coordenação do curso confere '
                  'e aprova ou devolve, e cada decisão fica registrada com autor e horário.</p>' +
                  fluxo([('1 · Preencher', 'Docente', 'declara as atividades do semestre, item por item, e envia.'),
                         ('2 · Avaliar', 'Coordenação', 'aprova ou devolve, dizendo o que ajustar.'),
                         ('3 · Arquivar', 'Relatório aprovado', 'não muda mais e sai em PDF com código de '
                                                                 'autenticidade.'),
                         ('4 · Conferir', 'Qualquer pessoa', 'valida um PDF impresso na tela pública de '
                                                             'validação.')]) +
                  '<div class="duas"><div>' +
                  '<h3 style="font-size:12pt">Quem usa o quê</h3>' +
                  tabela(['Perfil', 'O que faz'], [
                      ('<b>Docente</b>', 'Preenche e envia um relatório por curso em que dá aula no semestre. Corrige '
                                         'e reenvia quando a coordenação devolve.'),
                      ('<b>Coordenação</b>', 'Avalia os relatórios do curso que coordena e acompanha quem já '
                                             'entregou.'),
                      ('<b>Secretaria acadêmica</b>', 'Cadastra períodos, cursos, pessoas e vínculos, define senhas '
                                                      'provisórias e consulta todos os relatórios. Não preenche nem '
                                                      'avalia.')], ['34%', None]) +
                  '<p>A mesma pessoa pode ter mais de um perfil, como quem dá aula e coordena o mesmo curso. O perfil '
                  'vem do cadastro feito pela secretaria; ninguém escolhe o próprio perfil.</p>' +
                  '</div><div>' +
                  '<h3 style="font-size:12pt">Situações do relatório</h3>' +
                  tabela(['Situação', 'O que significa'], [
                      (NAO, 'O docente ainda não abriu o relatório deste curso.'),
                      (RASC, 'Em preenchimento. Só o docente e a secretaria veem.'),
                      (AGU, 'Enviado. Está com a coordenação, e o docente não edita mais.'),
                      (DEV, 'A coordenação pediu ajuste. O docente corrige e reenvia.'),
                      (APR, 'Encerrado. Não muda mais, por nenhum caminho.')], ['36%', None]) +
                  '</div></div>', quebra=False)

    regras = secao('Antes de começar', 'Entrar no sistema e as regras que mais confundem',
                   '<div class="duas"><div>' +
                   '<h3 style="font-size:12pt">Como entrar</h3>' +
                   '<ul><li>Entre com o <b>e-mail institucional</b> e a <b>senha</b> que a secretaria acadêmica '
                   'passou. Ninguém se cadastra sozinho: sem cadastro, procure a secretaria.</li>'
                   '<li>A primeira senha é <b>provisória</b>. No primeiro acesso, o sistema pede uma senha nova antes '
                   'de liberar as telas.</li>'
                   '<li>Esqueceu a senha? Peça outra provisória à secretaria.</li>'
                   '<li>Depois de <b>5 tentativas erradas</b>, o acesso por senha fica bloqueado por '
                   '<b>15 minutos</b>. A senha provisória nova da secretaria desbloqueia na hora.</li>'
                   '<li>Funciona no computador e no celular, no navegador, sem instalar nada.</li></ul>' +
                   dica('Quando a TI da instituição ativar o login com a conta Microsoft, a tela de entrada ganha o '
                        'botão <b>Entrar com a conta institucional</b>. O e-mail e a senha continuam valendo.') +
                   '</div><div>' +
                   '<h3 style="font-size:12pt">Regras que costumam confundir</h3>' +
                   '<ul><li><b>Um relatório por curso.</b> Quem dá aula em dois cursos no semestre tem dois '
                   'relatórios, enviados e avaliados em separado, cada um pela coordenação do seu curso.</li>'
                   '<li><b>Prazo do período.</b> Começar, editar e enviar só valem entre a abertura e o encerramento '
                   'do período letivo. Depois disso o relatório fica só para consulta.</li>'
                   '<li><b>Devolvido ganha prazo extra.</b> O relatório devolvido pode ser corrigido e reenviado até o '
                   'encerramento do período ou até <b>7 dias</b> depois da devolução, o que for mais tarde.</li>'
                   '<li><b>Horas saem do horário.</b> Ninguém digita horas: o docente escolhe início e fim, e o '
                   'sistema calcula. Dois itens no mesmo dia da semana não podem ter horários sobrepostos.</li>'
                   '<li><b>Aprovado não muda.</b> Não existe desaprovar nem editar relatório aprovado. É isso que '
                   'garante o PDF.</li>'
                   '<li><b>Quem avalia é automático.</b> O relatório vai para a primeira coordenação ativa do curso; o '
                   'docente não escolhe.</li></ul>' +
                   '</div></div>')

    # ---------------- Parte 1 · Docente
    p1 = parte('Parte 1', 'Docente', 'Quem usa: <b>docentes</b>',
               'Para declarar as horas atividades do semestre: um relatório por curso, com cada atividade em uma '
               'linha, e acompanhar a avaliação até a aprovação.',
               ['Entre com o e-mail e a senha; no primeiro acesso, troque a senha provisória.',
                'Na tela inicial, abra o relatório do curso.',
                'Adicione um item por atividade, com início e fim.',
                'Salve o rascunho quantas vezes quiser e, pronto, envie para avaliação.',
                'Se a coordenação devolver, corrija o que ela pediu e reenvie.',
                'Aprovado, baixe o PDF no Arquivo.'],
               [('1.1', 'Entrar e trocar a senha provisória'), ('1.2', 'Tela inicial'), ('1.3', 'Preencher o relatório'),
                ('1.4', 'Enviar para avaliação'), ('1.5', 'Corrigir um relatório devolvido'), ('1.6', 'Arquivo'),
                ('1.7', 'O PDF do relatório aprovado'), ('1.8', 'Alterar a senha')])

    s11 = passo('1.1', 'Entrar e trocar a senha provisória',
                'A tela de entrada é a mesma para todos os perfis. No primeiro acesso, ou depois de receber uma senha '
                'provisória nova, o sistema pede para escolher a sua.',
                '<div class="dois">' + fig(F['login'], 'baixa') + fig(F['troca'], 'baixa') + '</div>' +
                leg([(1, '<b>E-mail:</b> o institucional, o mesmo cadastrado pela secretaria.'),
                     (2, '<b>Senha:</b> a que você recebeu ou a que escolheu.'),
                     (3, '<b>Entrar:</b> abre a sua tela inicial, conforme o seu perfil.'),
                     (4, '<b>Perfis:</b> só informam; o perfil vem do cadastro, não se escolhe aqui.'),
                     (5, '<b>Validar documento:</b> para quem recebeu um relatório impresso e não tem conta (Parte '
                         '4).'),
                     (6, '<b>Nova senha:</b> de 8 a 128 caracteres, diferente da provisória.'),
                     (7, '<b>Repita a nova senha:</b> a mesma do campo de cima.'),
                     (8, '<b>Salvar e entrar:</b> grava a senha e abre o sistema. A provisória deixa de valer.'),
                     (9, '<b>Sair sem trocar:</b> volta para a entrada; no próximo acesso o pedido aparece de '
                         'novo.')], 3))

    s12 = passo('1.2', 'Tela inicial',
                'Mostra os seus relatórios do período aberto, um por curso em que você dá aula, e o prazo de entrega.',
                lado(F['home'],
                     leg([(1, '<b>Meus relatórios</b> e <b>Arquivo:</b> as duas áreas do docente.'),
                          (2, '<b>Prazo de entrega:</b> data limite do período e quantos dias faltam.'),
                          (3, '<b>Situação:</b> ' + RASC + ', ' + AGU + ', ' + DEV + ' ou ' + APR + '.'),
                          (4, '<b>Continuar preenchendo:</b> abre o relatório já começado.'),
                          (5, '<b>Começar relatório:</b> aparece no curso ' + NAO + '; abre o relatório em '
                              'branco.'),
                          (6, '<b>Devolvidos de períodos encerrados:</b> o que a coordenação pediu e até quando '
                              'reenviar.'),
                          (7, '<b>Corrigir e reenviar:</b> abre o relatório devolvido para ajuste.')], 1),
                     dica('Não aparece um curso em que você dá aula? O vínculo com o curso no período é cadastrado '
                          'pela secretaria acadêmica: procure-a.'), 'alta'))

    s13 = passo('1.3', 'Preencher o relatório',
                'Cada atividade é um item, com tipo, dia da semana, início, fim e descrição. O total soma sozinho.',
                lado(F['form'],
                     leg([(1, '<b>Situação</b> do relatório.'),
                          (2, '<b>Entrega até:</b> último dia e hora para enviar.'),
                          (3, '<b>Tipo de atividade:</b> escolha na lista.'),
                          (4, '<b>Dia da semana</b> em que a atividade acontece.'),
                          (5, '<b>Início</b> e <b>Fim:</b> de meia em meia hora; o fim depois do início.'),
                          (6, '<b>Horas:</b> calculadas do início e do fim.'),
                          (7, '<b>Lixeira:</b> remove o item.'),
                          (8, '<b>Descrição da atividade:</b> o que foi feito.'),
                          (9, '<b>Adicionar item de atividade:</b> nova linha em branco, logo abaixo.'),
                          (10, '<b>Total de horas atividades:</b> soma dos itens, na hora.'),
                          (11, '<b>Salvar rascunho:</b> guarda sem enviar.'),
                          (12, '<b>Enviar para avaliação:</b> salva e envia à coordenação.'),
                          (13, '<b>Trilha do documento:</b> tudo o que aconteceu, com autor e horário.')], 1),
                     dica('Dois itens no mesmo dia da semana não podem se sobrepor: 14:00–17:00 e 16:00–18:00 na '
                          'quarta são recusados. Encostar pode: 14:00–16:00 e 16:00–18:00.'), 'alta'))

    s14 = passo('1.4', 'Enviar para avaliação',
                'Ao clicar em <b>Enviar para avaliação</b>, o relatório vai sozinho para a coordenação do curso e fica '
                'só para leitura enquanto ela avalia.',
                lado(F['enviado'],
                     leg([(1, '<b>Aguardando avaliação:</b> enviado; não dá mais para editar.'),
                          (2, '<b>Itens em leitura:</b> como a coordenação vai ver.'),
                          (3, '<b>Enviado para avaliação:</b> registrado na trilha, com autor e horário.')], 1),
                     '<p>O envio é recusado, com a mensagem na tela, quando:</p>'
                     '<ul><li>o relatório não tem nenhum item;</li>'
                     '<li>o prazo de entrega já passou ou ainda não abriu;</li>'
                     '<li>o curso não tem coordenação ativa cadastrada (procure a secretaria acadêmica).</li></ul>'))

    s15 = passo('1.5', 'Corrigir um relatório devolvido',
                'Quando a coordenação devolve, o relatório volta a ser editável, com o pedido dela no topo. Ajuste e '
                'clique de novo em <b>Enviar para avaliação</b>.',
                lado(F['devolvido'],
                     leg([(1, '<b>Devolvido para ajuste:</b> voltou para você.'),
                          (2, '<b>Entrega até:</b> o prazo para reenviar, que pode ser maior que o do período.'),
                          (3, '<b>O que a coordenação pediu para ajustar:</b> o texto dela, com nome e data.'),
                          (4, '<b>Trilha:</b> cada devolução fica registrada, com a justificativa.')], 1),
                     dica('O prazo para reenviar é o encerramento do período ou 7 dias depois da devolução, o que for '
                          'mais tarde. Devolvido depois do fim do período aparece na tela inicial, em <b>Devolvidos de '
                          'períodos encerrados</b>.') +
                     '<p>Não há limite de devoluções: cada ida e volta fica na trilha.</p>'))

    s16 = passo('1.6', 'Arquivo',
                'Todos os seus relatórios, de todos os períodos. Parece pasta, mas é filtro: escolha ano, semestre e '
                'curso na árvore.',
                lado(F['arquivo'],
                     leg([(1, '<b>Filtros e busca:</b> curso, docente e tipo de atividade.'),
                          (2, '<b>Abas por situação</b>, já com a contagem.'),
                          (3, '<b>Árvore Ano › Semestre › Curso:</b> clique para abrir.'),
                          (4, '<b>Abrir</b> mostra o relatório; <b>PDF</b> baixa o aprovado.')], 1),
                     '<p>O <b>PDF</b> só aparece em relatório ' + APR + '.</p>'))

    s17 = passo('1.7', 'O PDF do relatório aprovado',
                'Gerado na hora do download, sempre igual: os dados do relatório, a validação eletrônica e o código de '
                'autenticidade.',
                lado(F['pdf'],
                     leg([(1, '<b>Número do relatório</b> (REL-ano-semestre-número).'),
                          (2, '<b>Atividades realizadas</b> e o total de horas.'),
                          (3, '<b>Validação eletrônica:</b> quem enviou e quem aprovou, com data e hora.'),
                          (4, '<b>Código de autenticidade:</b> cinco grupos de quatro caracteres.'),
                          (5, '<b>Trilha de auditoria:</b> o histórico do relatório.'),
                          (6, '<b>Rodapé</b> de cada página, com o número e o código.')], 1),
                     '<p>Logo abaixo do código, o PDF informa o endereço da tela de validação. Quem recebe o papel '
                     'pode conferir se ele foi emitido pelo SRHA (Parte 4).</p>', 'alta'))

    s18 = passo('1.8', 'Alterar a senha',
                'Pelo menu da conta, no canto superior direito, em qualquer tela.',
                '<div class="dois">' + fig(F['menu'], 'baixa') + fig(F['senha'], 'baixa') + '</div>' +
                leg([(1, '<b>Seu nome:</b> abre o menu da conta.'),
                     (2, '<b>Alterar senha:</b> abre a tela ao lado.'),
                     (3, '<b>Sair:</b> encerra a sessão neste navegador.'),
                     (4, '<b>Senha atual:</b> a que você usa hoje. Errar conta como tentativa.'),
                     (5, '<b>Nova senha:</b> de 8 a 128 caracteres, diferente da atual.'),
                     (6, '<b>Repita a nova senha.</b>'),
                     (7, '<b>Alterar senha:</b> grava e encerra as sessões abertas em outros aparelhos.')], 3) +
                dica('Esqueceu a senha atual? Não tem como trocar por aqui: peça uma senha provisória à secretaria '
                     'acadêmica.'))

    # ---------------- Parte 2 · Coordenação
    p2 = parte('Parte 2', 'Coordenação', 'Quem usa: <b>coordenação de curso</b>',
               'Para avaliar os relatórios do curso que você coordena: aprovar, ou devolver dizendo o que ajustar, e '
               'acompanhar quem já entregou no período.',
               ['Entre no sistema (1.1): a Fila de avaliação abre direto.',
                'Clique em Avaliar no relatório.',
                'Confira os itens e a trilha.',
                'Aprove ou devolva com a justificativa.',
                'No Acompanhamento, veja quem ainda não entregou.'],
               [('2.1', 'Fila de avaliação'), ('2.2', 'Avaliar um relatório'), ('2.3', 'Devolver para ajuste'),
                ('2.4', 'Aprovar'), ('2.5', 'Acompanhamento de entregas'), ('2.6', 'Quem está em cada situação'),
                ('2.7', 'Arquivo do curso')])

    s21 = passo('2.1', 'Fila de avaliação',
                'Os relatórios enviados para você, agrupados por curso. É a primeira tela da coordenação.',
                lado(F['fila'],
                     leg([(1, '<b>Quantos relatórios aguardam você.</b>'),
                          (2, '<b>Filtros:</b> período, curso e docente, além da busca.'),
                          (3, '<b>Abas:</b> Aguardando, Devolvidos e Aprovados, com a contagem.'),
                          (4, '<b>Curso:</b> um bloco por curso que você coordena.'),
                          (5, '<b>Esperando:</b> há quantos dias o relatório foi enviado.'),
                          (6, '<b>Avaliar:</b> abre o relatório para decidir.')], 1),
                     dica('Quem dá aula e também coordena entra pela tela de docente; a fila fica no menu '
                          '<b>Fila de avaliação</b>. Pode avaliar o próprio relatório: no curso que coordena, você é '
                          'quem avalia.')))

    s22 = passo('2.2', 'Avaliar um relatório',
                'O relatório aparece em leitura, com a trilha ao lado. A decisão fica no fim da página.',
                lado(F['avaliar'],
                     leg([(1, '<b>Situação</b> e há quanto tempo espera.'),
                          (2, '<b>Itens:</b> tipo, dia, horário, horas e descrição, sem edição.'),
                          (3, '<b>Trilha do documento:</b> envios e devoluções anteriores.'),
                          (4, '<b>Sua decisão · Aprovar:</b> encerra o relatório na hora, sem confirmação.'),
                          (5, '<b>Devolver para ajuste:</b> abre o campo da justificativa (2.3).')], 1),
                     dica('Aprovar não tem volta: o relatório aprovado não pode mais ser alterado nem devolvido. '
                          'Confira antes de clicar.', alerta=True)))

    s23 = passo('2.3', 'Devolver para ajuste',
                'Diga o que precisa mudar. O docente lê exatamente este texto, no topo do relatório e na trilha.',
                lado(F['devolver'],
                     leg([(1, '<b>O que precisa ser ajustado (obrigatório):</b> sem texto, a devolução é '
                              'recusada.'),
                          (2, '<b>Confirmar devolução:</b> devolve o relatório ao docente.')], 1),
                     '<p>O docente ganha prazo para corrigir: até o encerramento do período ou 7 dias depois da '
                     'devolução, o que for mais tarde. Não há limite de devoluções.</p>'))

    s24 = passo('2.4', 'Aprovar',
                'Depois de aprovar, o relatório ganha o carimbo de aprovado e a decisão sai da tela.',
                lado(F['aprovado'],
                     leg([(1, '<b>Carimbo Aprovado:</b> com a data, a hora e quem aprovou.'),
                          (2, '<b>Trilha:</b> o evento de aprovação.')], 1),
                     '<p>A partir daqui o PDF fica disponível no Arquivo, para o docente, a coordenação e a '
                     'secretaria.</p>'))

    s25 = passo('2.5', 'Acompanhamento de entregas',
                'Quantos docentes de cada curso estão em cada situação no período. Responde à pergunta "quem ainda não '
                'entregou?".',
                lado(F['acomp'],
                     leg([(1, '<b>Período:</b> o atual aparece primeiro; troque para ver os anteriores.'),
                          (2, '<b>Busca e filtros:</b> docente, curso e situação.'),
                          (3, '<b>Números:</b> clique para ver quem está naquela situação (2.6).'),
                          (4, '<b>Proporção:</b> a barra do curso, com as cores da legenda.'),
                          (5, '<b>Legenda</b> das cores.')], 1),
                     '<p>' + NAO + ' conta quem tem vínculo com o curso no período e nunca abriu o relatório.</p>'))

    s26 = passo('2.6', 'Quem está em cada situação',
                'Clicar em um número do Acompanhamento abre a lista de docentes daquela situação, no curso.',
                lado(F['lista'],
                     leg([(1, '<b>Abrir:</b> vai para o relatório.'),
                          (2, '<b>Copiar lista:</b> copia os nomes, para mandar por e-mail ou mensagem.')], 1),
                     '<p>Na lista de ' + NAO + ' não há o que abrir: o relatório ainda não existe.</p>',
                     estreita=True))

    s27 = passo('2.7', 'Arquivo do curso',
                'O mesmo Arquivo do docente (1.6), com todos os docentes do curso que você coordena.',
                lado(F['arq_coord'],
                     leg([(1, '<b>Abas por situação</b>, inclusive Não entregues.'),
                          (2, '<b>Quantos entregaram</b> no curso e no período.'),
                          (3, '<b>Rascunho</b> não tem Abrir: só o docente vê antes de enviar.'),
                          (4, '<b>Abrir</b> e <b>PDF</b> do aprovado.')], 1)))

    # ---------------- Parte 3 · Secretaria
    p3 = parte('Parte 3', 'Secretaria acadêmica', 'Quem usa: <b>secretaria acadêmica</b>',
               'Para manter o cadastro que decide quem preenche e quem avalia: períodos letivos, cursos, pessoas e '
               'vínculos. A secretaria consulta todos os relatórios, mas não preenche nem avalia.',
               ['A cada semestre: cadastre o período e renove os vínculos do anterior.',
                'Na primeira vez: cursos, depois pessoas, depois vínculos (à mão ou por planilha).',
                'Passe a senha provisória a quem vai entrar com e-mail e senha.',
                'Acompanhe as entregas e extraia a planilha do período.'],
               [('3.1', 'Tela inicial'), ('3.2', 'Períodos letivos'), ('3.3', 'Cadastrar um período'),
                ('3.4', 'Renovar os vínculos do período anterior'), ('3.5', 'Cursos'), ('3.6', 'Cadastrar um curso'),
                ('3.7', 'Usuários'), ('3.8', 'Cadastrar uma pessoa'), ('3.9', 'Senha provisória'),
                ('3.10', 'Vínculos de uma pessoa'), ('3.11', 'Importação por planilha'), ('3.12', 'Vínculos'),
                ('3.13', 'Vincular um docente'), ('3.14', 'Coordenação dos cursos'),
                ('3.15', 'Acompanhamento e extração'), ('3.16', 'Consultar um relatório e a trilha')])

    s31 = passo('3.1', 'Tela inicial',
                'Três indicadores e os atalhos para tudo que a secretaria faz.',
                lado(F['sec'],
                     leg([(1, '<b>Cursos ativos</b> e <b>Usuários ativos.</b>'),
                          (2, '<b>Período letivo:</b> o atual, a situação e as datas de entrega.'),
                          (3, '<b>Cadastros:</b> Cursos, Usuários, Vínculos e Períodos letivos.'),
                          (4, '<b>Consultas:</b> Acompanhamento, Arquivo e Validar documento.')], 1)))

    s32 = passo('3.2', 'Períodos letivos',
                'Cada período define a janela em que os docentes podem começar, editar e enviar o relatório.',
                lado(F['periodos'],
                     leg([(1, '<b>Novo período:</b> cadastra o semestre (3.3).'),
                          (2, '<b>Abas:</b> Agendados, Abertos e Encerrados.'),
                          (3, '<b>Situação:</b> sai das datas de abertura e encerramento.'),
                          (4, '<b>Lápis:</b> altera as datas.')], 1),
                     dica('Precisa dar mais prazo? Edite a data de encerramento. Período encerrado não aceita vínculo '
                          'novo; para corrigir um vínculo, estenda o encerramento antes.') +
                     '<p>Ano e semestre de um período com relatório aprovado não mudam, porque o PDF já emitido traz o '
                     'período. As datas podem mudar.</p>'))

    s33 = passo('3.3', 'Cadastrar um período',
                'Informe ano, semestre e a janela de entrega. Ao salvar, se o período anterior tiver docentes, o '
                'sistema abre a renovação dos vínculos (3.4).',
                lado(F['novo_periodo'],
                     leg([(1, '<b>Ano.</b>'), (2, '<b>Semestre:</b> 1 ou 2.'),
                          (3, '<b>Abertura da submissão:</b> data e hora em que a entrega abre.'),
                          (4, '<b>Encerramento da submissão:</b> depois da abertura.')], 1),
                     '<p>Não pode haver dois períodos com o mesmo ano e semestre. Clique em <b>Salvar período</b> '
                     'para gravar.</p>', estreita=True))

    s34 = passo('3.4', 'Renovar os vínculos do período anterior',
                'O período novo nasce sem docentes. A renovação traz quem dava aula no período anterior, curso por '
                'curso, todos marcados: desmarque quem saiu e confirme.',
                lado(F['renovar'],
                     leg([(1, '<b>Para o período:</b> o que vai receber os vínculos.'),
                          (2, '<b>Curso:</b> quantos estão marcados e <b>Desmarcar todos</b>.'),
                          (3, '<b>Docente:</b> desmarque quem não dá mais aula no curso.')], 1),
                     '<p>O botão <b>Renovar</b> mostra quantos vínculos vão ser criados. A renovação só acrescenta: '
                     'não apaga nada e não copia relatório. Ficam de fora docentes e cursos inativos e quem já está no '
                     'período.</p><p>Também se abre por <b>Renovar do período anterior</b>, em Vínculos (3.12).</p>',
                     'alta', estreita=True))

    s35 = passo('3.5', 'Cursos',
                'Os cursos da instituição, com a coordenação e quantos docentes têm no período atual.',
                lado(F['cursos'],
                     leg([(1, '<b>Importar planilha:</b> vários cursos de uma vez (3.11).'),
                          (2, '<b>Novo curso</b> (3.6).'),
                          (3, '<b>Ativos</b> e <b>Inativos.</b>'),
                          (4, '<b>Código:</b> é por ele que as planilhas acham o curso.'),
                          (5, '<b>Coordenação</b> cadastrada.'),
                          (6, '<b>Docentes</b> com vínculo no período atual.')], 1),
                     dica('Curso não se exclui: inative. O inativo deixa de receber vínculos novos e o histórico '
                          'continua.')))

    s36 = passo('3.6', 'Cadastrar um curso',
                'Pelo botão <b>Novo curso</b>; o lápis da lista abre a mesma janela para alterar.',
                lado(F['novo_curso'],
                     leg([(1, '<b>Código:</b> de 2 a 20 letras sem acento, números ou hífen, como ENF ou DIR-01. '
                              'Fica em maiúsculas e não se repete.'),
                          (2, '<b>Nome do curso.</b>'),
                          (3, '<b>Curso ativo:</b> desmarque para inativar.')], 1),
                     '<p>O código pode ser alterado depois: vínculos e relatórios continuam ligados ao curso.</p>',
                     estreita=True))

    s37 = passo('3.7', 'Usuários',
                'Todas as pessoas com acesso. Em cada linha, três ações: senha, vínculos e cadastro.',
                lado(F['usuarios'],
                     leg([(1, '<b>Importar planilha</b> (3.11).'),
                          (2, '<b>Novo usuário</b> (3.8).'),
                          (3, '<b>Filtros:</b> perfil, curso, período e situação da senha.'),
                          (4, '<b>Ativos</b> e <b>Inativos.</b>'),
                          (5, '<b>Perfil:</b> sai dos vínculos e da marcação de secretaria.'),
                          (6, '<b>Cadeado:</b> senha provisória (3.9).'),
                          (7, '<b>Corrente:</b> vínculos da pessoa (3.10).'),
                          (8, '<b>Lápis:</b> nome, e-mail, ativo e secretaria.')], 1),
                     dica('Pessoa não se exclui: inative. Quem foi inativado perde o acesso na hora, e o histórico '
                          'dele continua. Sempre fica ao menos uma secretaria ativa.')))

    s38 = passo('3.8', 'Cadastrar uma pessoa',
                'Docente e coordenação não se marcam aqui: vêm do vínculo com o curso (3.10).',
                lado(F['novo_usuario'],
                     leg([(1, '<b>Nome.</b>'),
                          (2, '<b>E-mail institucional:</b> é com ele que a pessoa entra. Não se repete.'),
                          (3, '<b>Usuário ativo:</b> desmarque para tirar o acesso.'),
                          (4, '<b>Secretaria acadêmica:</b> dá o perfil de secretaria.')], 1),
                     '<p>Depois de salvar, defina a senha provisória (3.9) para a pessoa entrar com e-mail e '
                     'senha.</p>', estreita=True))

    s39 = passo('3.9', 'Senha provisória',
                'Pelo cadeado da linha da pessoa. Serve para o primeiro acesso e para quem esqueceu a senha.',
                lado(F['senha_prov'],
                     leg([(1, '<b>Situação atual:</b> sem senha, provisória ou definida pela pessoa.'),
                          (2, '<b>Senha provisória:</b> de 8 a 128 caracteres. Passe-a à pessoa.')], 1),
                     '<p>No primeiro acesso a pessoa escolhe outra senha (1.1). A senha anterior deixa de valer e a '
                     'conta é desbloqueada. Fica registrado que foi você quem definiu a senha provisória.</p>' +
                     dica('A secretaria nunca vê a senha que a pessoa escolheu, só a provisória que ela mesma '
                          'definiu.'), estreita=True))

    s310 = passo('3.10', 'Vínculos de uma pessoa',
                 'Pela corrente da linha da pessoa: onde ela coordena e em quais cursos dá aula em cada período.',
                 '<div class="dois">' + fig(F['vinc_pessoa'], 'media') + fig(F['acrescentar'], 'media') + '</div>' +
                 leg([(1, '<b>Coordenação:</b> cursos que a pessoa coordena.'),
                      (2, '<b>Docência:</b> por período; o atual primeiro.'),
                      (3, '<b>Lixeira:</b> remove o vínculo.'),
                      (4, '<b>Ver períodos anteriores:</b> mostra os vínculos antigos.'),
                      (5, '<b>Como:</b> docente (dá aula) ou coordenação do curso.'),
                      (6, '<b>Curso.</b>'),
                      (7, '<b>Período:</b> só para docente, e só os não encerrados.'),
                      (8, '<b>Voltar</b> sem vincular; <b>Vincular</b> grava.')], 4))

    s311 = passo('3.11', 'Importação por planilha',
                 'Cursos, usuários e vínculos também entram por planilha (CSV). A janela explica as colunas e oferece '
                 'o modelo.',
                 lado(F['importar'],
                      leg([(1, '<b>Colunas:</b> obrigatórias e opcionais, com exemplo.'),
                           (2, '<b>Baixar modelo (CSV):</b> a planilha já com o cabeçalho certo.'),
                           (3, '<b>Selecionar planilha</b> e depois <b>Importar.</b>')], 1),
                      tabela(['Regra', 'Como funciona'], [
                          ('<b>Tudo ou nada</b>', 'Uma linha com erro e nada é gravado; a lista mostra o que '
                                                  'corrigir.'),
                          ('<b>Reimportar</b>', 'A mesma planilha de novo não muda nada.'),
                          ('<b>Só acrescenta</b>', 'Nenhuma planilha remove vínculo.'),
                          ('<b>Curso pelo código</b>', 'Nunca pelo nome: ENF, não Enfermagem.'),
                          ('<b>Pessoa já cadastrada</b>', 'O e-mail acha a pessoa; o nome é atualizado.'),
                          ('<b>Coordenação</b>', 'Gravada na ordem da planilha: a primeira ativa avalia.')],
                          ['34%', None]), 'alta', estreita=True))

    s312 = passo('3.12', 'Vínculos',
                 'Quem dá aula em qual curso, por período, e quem coordena cada curso. Abre nos períodos atuais.',
                 lado(F['vinculos'],
                      leg([(1, '<b>Docentes</b> e <b>Coordenadores:</b> os dois tipos de vínculo.'),
                           (2, '<b>Renovar do período anterior</b> (3.4). Ao lado, <b>Importar planilha</b> e '
                               '<b>Vincular docente</b> (3.13).'),
                           (3, '<b>Períodos atuais:</b> troque para ver os anteriores.'),
                           (4, '<b>Lixeira:</b> remove o vínculo.')], 1),
                      dica('Vínculo de docente que já tem relatório no curso não pode ser removido, e período '
                           'encerrado não ganha nem perde docente.')))

    s313 = passo('3.13', 'Vincular um docente',
                 'Pelo botão <b>Vincular docente</b>: liga a pessoa ao curso em um período.',
                 lado(F['vincular'],
                      leg([(1, '<b>Curso:</b> pelo código e nome.'),
                           (2, '<b>Docente.</b>'),
                           (3, '<b>Período:</b> só os não encerrados.')], 1),
                      '<p>Com o vínculo, o curso aparece na tela inicial do docente naquele período. Pessoa ou curso '
                      'inativo não recebe vínculo novo.</p>', estreita=True))

    s314 = passo('3.14', 'Coordenação dos cursos',
                 'Na aba <b>Coordenadores</b>: quem coordena cada curso. É daqui que sai quem avalia.',
                 lado(F['coord'],
                      leg([(1, '<b>Coordenadores:</b> a aba.'),
                           (2, '<b>Vincular coordenador:</b> liga a pessoa ao curso, sem período.'),
                           (3, '<b>Mais de uma coordenação</b> no mesmo curso.'),
                           (4, '<b>Lixeira:</b> remove o vínculo.')], 1),
                      '<p>Quem avalia é a primeira coordenação <b>ativa</b> do curso, na ordem em que foi cadastrada. '
                      'Se ela for inativada, a próxima assume os relatórios.</p>' +
                      dica('Curso sem nenhuma coordenação ativa não recebe relatório: o docente vê a mensagem e não '
                           'consegue enviar.')))

    s315 = passo('3.15', 'Acompanhamento e extração',
                 'O mesmo Acompanhamento da coordenação (2.5), com todos os cursos, e a extração da planilha do '
                 'período.',
                 '<div class="lado">' + fig(F['acomp_sec'], 'media') + '<div>' +
                 leg([(1, '<b>Período.</b>'),
                      (2, '<b>Extrair planilha:</b> baixa um CSV do período.'),
                      (3, '<b>Filtros:</b> curso e situação.'),
                      (4, '<b>Número:</b> abre a lista de quem está ali.'),
                      (5, '<b>Copiar lista:</b> os nomes, para cobrar quem falta.')], 1) +
                 fig(F['nao_iniciados'], 'baixa') +
                 '<p>A planilha traz uma linha por item de atividade, com curso, docente, situação, horário, horas e '
                 'datas de envio e aprovação. Ela não segue os filtros da tela.</p></div></div>')

    s316 = passo('3.16', 'Consultar um relatório e a trilha',
                 'A secretaria abre qualquer relatório pelo Arquivo ou pelo Acompanhamento, sempre em leitura.',
                 lado(F['rel_sec'],
                      leg([(1, '<b>Pedido de ajuste</b>, quando houver.'),
                          (2, '<b>Trilha do documento:</b> criação, envios, devoluções e aprovação, com autor e '
                              'horário.')], 1),
                      '<p>A trilha não se apaga nem se altera. É ela que responde quem fez o quê e quando.</p>'))

    # ---------------- Parte 4 · Validação
    p4 = parte('Parte 4', 'Validação de documento', 'Quem usa: <b>qualquer pessoa, sem conta</b>',
               'Para conferir se um relatório impresso ou em PDF foi emitido pelo SRHA. A tela é pública: o link '
               'está na entrada do sistema e no próprio PDF.',
               ['Abra Validar documento.', 'Anexe o PDF ou digite o código impresso.',
                'Compare o resumo da tela com o papel.'],
               [('4.1', 'Validar um documento')])

    s41 = passo('4.1', 'Validar um documento',
                'Anexe o PDF ou digite o código de autenticidade. A tela mostra o resumo oficial do relatório.',
                '<div class="dois" style="grid-template-columns: 1fr 1fr 1fr">' + fig(F['validar'], 'baixa') +
                fig(F['valido'], 'baixa') + fig(F['invalido'], 'baixa') + '</div>' +
                leg([(1, '<b>Selecionar PDF:</b> o arquivo baixado do SRHA.'),
                     (2, '<b>Código de autenticidade:</b> se só tiver o papel, digite o código.'),
                     (3, '<b>Validar documento.</b>'),
                     (4, '<b>Documento autêntico:</b> o código é de um relatório aprovado no SRHA.'),
                     (5, '<b>Resumo:</b> compare com o papel. Qualquer diferença indica alteração.'),
                     (6, '<b>Documento não reconhecido:</b> confira a digitação.')], 3) +
                dica('O código destrava a conferência, mas quem prova o conteúdo é a comparação: o resumo da tela '
                     'precisa bater com o papel. Por privacidade, a tela não mostra e-mail, itens nem a trilha. PDF '
                     'escaneado ou salvo por outro programa perde o código embutido; nesse caso, digite o código.'))

    duvidas = secao('Para consultar', 'Dúvidas frequentes',
                    tabela(['Situação', 'O que fazer'], [
                        ('"E-mail ou senha incorretos."', 'Confira o e-mail institucional. Depois de 5 tentativas '
                                                          'erradas, o acesso por senha fica bloqueado por 15 minutos: '
                                                          'espere, ou peça uma senha provisória à secretaria.'),
                        ('Esqueci a senha.', 'Peça uma senha provisória à secretaria acadêmica (3.9).'),
                        ('"Usuário inativo. Procure a secretaria acadêmica."', 'O cadastro foi inativado. Só a '
                                                                              'secretaria reativa.'),
                        ('A tela ficou bloqueada: "Sua sessão foi encerrada" ou "Outra conta entrou neste '
                         'navegador".', 'Você saiu ou trocou de conta em outra aba. Entre de novo ou continue com a '
                                        'conta atual.'),
                        ('O curso em que dou aula não aparece.', 'Falta o vínculo com o curso no período. Procure a '
                                                                'secretaria.'),
                        ('"Adicione ao menos um item de atividade antes de enviar o relatório."',
                         'Inclua os itens (1.3) e envie de novo.'),
                        ('"Há horários sobrepostos em ..."', 'Dois itens do mesmo dia se cruzam. Ajuste início ou fim '
                                                             '(encostar pode).'),
                        ('"O prazo de entrega deste relatório encerrou em ..."', 'A janela do período acabou. A '
                                                                                'secretaria pode estender o '
                                                                                'encerramento.'),
                        ('"Nenhum coordenador ativo vinculado a este curso..."', 'A secretaria precisa cadastrar a '
                                                                                'coordenação do curso (3.14).'),
                        ('Enviei com erro. Dá para corrigir?', 'Não enquanto aguarda avaliação. Peça à coordenação '
                                                               'que devolva.'),
                        ('Aprovei por engano.', 'Não há como desfazer: o aprovado não muda.'),
                        ('"Justificativa é obrigatória para devolver o relatório."', 'Escreva o que precisa ser '
                                                                                     'ajustado (2.3).'),
                        ('Não vejo o relatório de um docente do meu curso.', 'Rascunho só aparece depois de enviado; '
                                                                             'no Acompanhamento ele conta como Em '
                                                                             'elaboração.'),
                        ('Não consigo remover um vínculo de docente.', 'Ele já tem relatório no curso, ou o período '
                                                                       'está encerrado.'),
                        ('A planilha não importou nada.', 'É tudo ou nada: corrija as linhas apontadas e importe de '
                                                          'novo.'),
                        ('"Documento não reconhecido" na validação.', 'Confira a digitação do código; se estiver '
                                                                      'igual ao impresso, o documento não é '
                                                                      'autêntico.')],
                           ['40%', None], 'duv'))

    estilo = ESTILO if TEMA == 'classico' else ESTILO_EDITORIAL
    return ''.join([estilo, abertura, sumario_auto(), visao, regras, p1, s11, s12, s13, s14, s15, s16, s17, s18,
                    p2, s21, s22, s23, s24, s25, s26, s27,
                    p3, s31, s32, s33, s34, s35, s36, s37, s38, s39, s310, s311, s312, s313, s314, s315, s316,
                    p4, s41, duvidas])


if __name__ == '__main__':
    pdf = gerar(cfg, corpo())
    print(pdf, '-', paginas(pdf), 'páginas')
