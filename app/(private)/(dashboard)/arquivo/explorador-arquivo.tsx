"use client";

import { useMemo, useState } from "react";
import type { SituacaoRelatorio } from "../../../../generated/prisma/client";
import { CabecalhoAdmin } from "../../../../components/CabecalhoAdmin";
import { CampoBusca } from "../../../../components/CampoBusca";
import { AbasFiltro } from "../../../../components/AbasFiltro";
import { SeletorFiltro } from "../../../../components/SeletorFiltro";
import { classeCartao } from "../../../../components/Cartao";
import { CabecalhoGrade, CartaoGrade, LinhaGrade } from "../../../../components/Grade";
import { Horas } from "../../../../components/Horas";
import { LinkAcao, classeLinkAcao } from "../../../../components/LinkAcao";
import { SituacaoPill } from "../../../../components/SituacaoPill";
import { Pill } from "../../../../components/Pill";
import { IconeChevron } from "../../../../components/Icones";
import { formatarData } from "../../../../lib/formato";
import { useBusca } from "../../../../lib/hooks/useBusca";
import { useFiltros } from "../../../../lib/hooks/useFiltros";
import { contem, opcoesUnicas } from "../../../../lib/filtro";
import { LimparFiltros } from "../../../../components/LimparFiltros";

export type LinhaArquivo = {
  vinculoId: number;
  ano: number;
  semestre: number;
  periodoLetivoId: number;
  aberturaSubmissao: Date;
  encerramentoSubmissao: Date;
  cursoId: number;
  cursoNome: string;
  docenteId: number;
  docenteNome: string;
  relatorioId: number | null;
  situacao: SituacaoRelatorio | null;
  horas: number | null;
  tipoAtividadeIds: number[];
  aprovadoEm: Date | null;
  podeAvaliar: boolean;
};

// "nao-entregue" é a linha sem relatório — vínculo sem linha em Relatorio.
type AbaSituacao = "todos" | "nao-entregue" | SituacaoRelatorio;

const ABAS_SITUACAO: { valor: AbaSituacao; rotulo: string }[] = [
  { valor: "todos", rotulo: "Todos" },
  { valor: "nao-entregue", rotulo: "Não entregues" },
  { valor: "RASCUNHO", rotulo: "Rascunhos" },
  { valor: "AGUARDANDO_AVALIACAO", rotulo: "Aguardando" },
  { valor: "DEVOLVIDO_PARA_AJUSTE", rotulo: "Devolvidos" },
  { valor: "APROVADO", rotulo: "Aprovados" },
];

const COLUNAS = "grid-cols-[2fr_1.2fr_.7fr_1fr_130px]";

type Selecao = { ano: number; semestre: number; cursoId: number };

function primeiraSelecao(linhas: LinhaArquivo[], ano?: number, semestre?: number): Selecao {
  const anoEscolhido = ano ?? Math.max(...linhas.map((linha) => linha.ano));
  const doAno = linhas.filter((linha) => linha.ano === anoEscolhido);
  const semestreEscolhido = semestre ?? Math.max(...doAno.map((linha) => linha.semestre));
  const doSemestre = doAno.filter((linha) => linha.semestre === semestreEscolhido);
  const cursoEscolhido = [...new Set(doSemestre.map((linha) => linha.cursoId))].sort((a, b) => {
    const nomeA = doSemestre.find((linha) => linha.cursoId === a)!.cursoNome;
    const nomeB = doSemestre.find((linha) => linha.cursoId === b)!.cursoNome;
    return nomeA.localeCompare(nomeB, "pt-BR");
  })[0];
  return { ano: anoEscolhido, semestre: semestreEscolhido, cursoId: cursoEscolhido };
}

type NoAno = { ano: number; semestres: NoSemestre[] };
type NoSemestre = { semestre: number; cursos: { cursoId: number; cursoNome: string }[] };

function chaveSemestre(ano: number, semestre: number): string {
  return `${ano}:${semestre}`;
}

export function ExploradorArquivo({
  linhas,
  tipos,
}: {
  linhas: LinhaArquivo[];
  tipos: { id: number; descricao: string }[];
}) {
  const [selecao, setSelecao] = useState<Selecao>(() => primeiraSelecao(linhas));
  // Os filtros somam à seleção da árvore (RF16) e continuam valendo ao
  // trocar de curso ou período.
  const busca = useBusca();
  const filtros = useFiltros("abrangencia", "tipo", "docente");
  const { abrangencia, tipo, docente } = filtros.valores;
  const filtrando = busca.normalizado !== "" || filtros.ativos;
  const [aba, setAba] = useState<AbaSituacao>("todos");
  // Expandir/recolher é independente de selecionar — a árvore é navegável
  // como pasta (abre vários ramos ao mesmo tempo), mesmo que o filtro
  // aplicado no painel seja sempre um único ano/semestre/curso.
  const [anosAbertos, setAnosAbertos] = useState<Set<number>>(() => new Set([selecao.ano]));
  const [semestresAbertos, setSemestresAbertos] = useState<Set<string>>(
    () => new Set([chaveSemestre(selecao.ano, selecao.semestre)]),
  );
  const agora = useMemo(() => new Date(), []);

  const arvore = useMemo<NoAno[]>(() => {
    const porAno = new Map<number, Map<number, Map<number, string>>>();
    for (const linha of linhas) {
      const semestres = porAno.get(linha.ano) ?? new Map();
      porAno.set(linha.ano, semestres);
      const cursos = semestres.get(linha.semestre) ?? new Map();
      semestres.set(linha.semestre, cursos);
      cursos.set(linha.cursoId, linha.cursoNome);
    }
    return [...porAno.entries()]
      .sort((a, b) => b[0] - a[0])
      .map(([ano, semestresMap]) => ({
        ano,
        semestres: [...semestresMap.entries()]
          .sort((a, b) => b[0] - a[0])
          .map(([semestre, cursosMap]) => ({
            semestre,
            cursos: [...cursosMap.entries()]
              .map(([cursoId, cursoNome]) => ({ cursoId, cursoNome }))
              .sort((a, b) => a.cursoNome.localeCompare(b.cursoNome, "pt-BR")),
          })),
      }));
  }, [linhas]);

  const anoTemPeriodoAberto = (ano: number) =>
    linhas.some(
      (linha) => linha.ano === ano && agora >= linha.aberturaSubmissao && agora <= linha.encerramentoSubmissao,
    );

  // A abrangência alarga a lista para além do curso marcado na árvore:
  // "" é o curso, "semestre" são todos os cursos dele e "tudo" é o arquivo inteiro.
  const grupoAtual = useMemo(
    () =>
      linhas
        .filter(
          (linha) =>
            abrangencia === "tudo" ||
            (linha.ano === selecao.ano &&
              linha.semestre === selecao.semestre &&
              (abrangencia === "semestre" || linha.cursoId === selecao.cursoId)),
        )
        .sort(
          (a, b) =>
            a.docenteNome.localeCompare(b.docenteNome, "pt-BR") ||
            b.ano - a.ano ||
            b.semestre - a.semestre ||
            a.cursoNome.localeCompare(b.cursoNome, "pt-BR"),
        ),
    [linhas, selecao, abrangencia],
  );

  // Contagem de cada aba já com busca e tipo aplicados — o número é o que
  // aparece ao clicar nela.
  const filtradoSemAba = useMemo(
    () =>
      grupoAtual.filter(
        (linha) =>
          contem(busca.normalizado, linha.docenteNome, linha.cursoNome) &&
          (!docente || linha.docenteId === Number(docente)) &&
          (!tipo || linha.tipoAtividadeIds.includes(Number(tipo))),
      ),
    [grupoAtual, busca.normalizado, docente, tipo],
  );
  const contagens = useMemo(() => {
    const porAba = new Map<AbaSituacao, number>([["todos", filtradoSemAba.length]]);
    for (const linha of filtradoSemAba) {
      const situacao = linha.situacao ?? "nao-entregue";
      porAba.set(situacao, (porAba.get(situacao) ?? 0) + 1);
    }
    return porAba;
  }, [filtradoSemAba]);
  const visiveis = useMemo(
    () => (aba === "todos" ? filtradoSemAba : filtradoSemAba.filter((linha) => (linha.situacao ?? "nao-entregue") === aba)),
    [filtradoSemAba, aba],
  );

  const periodoAtual = grupoAtual[0];
  // Rascunho ainda não saiu das mãos do docente, e devolvido voltou para elas
  // (a fila chama de "Com o docente") — entregue é o que está com a
  // coordenação ou já foi aprovado.
  const totalEntregues = grupoAtual.filter(
    (linha) => linha.situacao === "AGUARDANDO_AVALIACAO" || linha.situacao === "APROVADO",
  ).length;

  // Um clique só, na própria linha: fecha se já estava aberta, abre e
  // seleciona (filtra o painel) se estava fechada — igual clicar numa pasta.
  function alternarAno(ano: number) {
    const estavaAberto = anosAbertos.has(ano);
    setAnosAbertos((atual) => {
      const novo = new Set(atual);
      if (estavaAberto) {
        novo.delete(ano);
      } else {
        novo.add(ano);
      }
      return novo;
    });
    if (!estavaAberto) {
      const nova = primeiraSelecao(linhas, ano);
      setSelecao(nova);
      setSemestresAbertos((atual) => new Set(atual).add(chaveSemestre(ano, nova.semestre)));
    }
  }

  function alternarSemestre(ano: number, semestre: number) {
    const chave = chaveSemestre(ano, semestre);
    const estavaAberto = semestresAbertos.has(chave);
    setSemestresAbertos((atual) => {
      const novo = new Set(atual);
      if (estavaAberto) {
        novo.delete(chave);
      } else {
        novo.add(chave);
      }
      return novo;
    });
    if (!estavaAberto) {
      setSelecao(primeiraSelecao(linhas, ano, semestre));
    }
  }

  function selecionarCurso(ano: number, semestre: number, cursoId: number) {
    setSelecao({ ano, semestre, cursoId });
    // Clicar num curso é pedir aquele curso: a abrangência volta a ele.
    filtros.definir("abrangencia")("");
  }

  return (
    <div className="flex flex-col gap-5">
      <CabecalhoAdmin
        titulo="Arquivo"
        subtitulo={
          <p className="text-[15px] text-tinta-suave">Ano › Semestre › Curso. Parece pasta, é filtro.</p>
        }
      />

      <div className="flex flex-wrap gap-2">
        <CampoBusca
          id="busca-arquivo"
          rotuloAcessivel="Buscar por nome do docente ou do curso"
          placeholder="Buscar por docente ou curso…"
          valor={busca.valor}
          onChange={busca.definir}
        />
        <SeletorFiltro
          id="filtro-abrangencia-arquivo"
          rotuloAcessivel="Onde procurar"
          valor={abrangencia}
          onChange={filtros.definir("abrangencia")}
          todos="No curso selecionado"
          opcoes={[
            { valor: "semestre", rotulo: "Em todos os cursos do semestre" },
            { valor: "tudo", rotulo: "Em todo o arquivo" },
          ]}
        />
        <SeletorFiltro
          id="filtro-docente-arquivo"
          rotuloAcessivel="Filtrar por docente"
          valor={docente}
          onChange={filtros.definir("docente")}
          todos="Todos os docentes"
          opcoes={opcoesUnicas(linhas, (l) => ({ valor: l.docenteId, rotulo: l.docenteNome }))}
        />
        <SeletorFiltro
          id="filtro-tipo-arquivo"
          rotuloAcessivel="Filtrar por tipo de atividade"
          valor={tipo}
          onChange={filtros.definir("tipo")}
          todos="Todos os tipos de atividade"
          opcoes={tipos.map((t) => ({ valor: t.id, rotulo: t.descricao }))}
        />
        <LimparFiltros ativo={filtrando} onLimpar={() => { filtros.limpar(); busca.definir(""); }} />
        <AbasFiltro
          aba={aba}
          onMudar={setAba}
          opcoes={ABAS_SITUACAO.map((item) => ({ ...item, contagem: contagens.get(item.valor) ?? 0 }))}
        />
      </div>

      <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-[300px_1fr]">
        <nav aria-label="Navegação do arquivo" className={`overflow-hidden p-2 ${classeCartao}`}>
          <div className="px-3 pt-2 pb-2.5 text-[13px] font-semibold text-tinta-suave">Períodos</div>
          {arvore.map((noAno) => {
            const anoAberto = anosAbertos.has(noAno.ano);
            return (
              <div key={noAno.ano}>
                <button
                  type="button"
                  onClick={() => alternarAno(noAno.ano)}
                  aria-expanded={anoAberto}
                  className={`flex min-h-11 w-full items-center gap-2 rounded-lg px-3 py-2.5 text-left text-[15px] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-azul-interativo ${
                    noAno.ano === selecao.ano ? "font-bold text-tinta" : "font-medium text-tinta-suave hover:bg-papel"
                  }`}
                >
                  <IconeChevron
                    className={`h-3.5 w-3.5 flex-none transition-transform ${anoAberto ? "rotate-90" : ""}`}
                  />
                  {noAno.ano}
                  {anoTemPeriodoAberto(noAno.ano) && (
                    <span className="text-[13px] font-normal text-tinta-suave">· em andamento</span>
                  )}
                </button>
                {anoAberto &&
                  noAno.semestres.map((noSemestre) => {
                    const chave = chaveSemestre(noAno.ano, noSemestre.semestre);
                    const semestreAberto = semestresAbertos.has(chave);
                    const semestreSelecionado =
                      noAno.ano === selecao.ano && noSemestre.semestre === selecao.semestre;
                    return (
                      <div key={chave}>
                        <button
                          type="button"
                          onClick={() => alternarSemestre(noAno.ano, noSemestre.semestre)}
                          aria-expanded={semestreAberto}
                          className={`flex min-h-11 w-full items-center gap-2 rounded-lg py-2.5 pr-3 pl-7 text-left text-[15px] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-azul-interativo ${
                            semestreSelecionado ? "font-semibold text-tinta" : "text-tinta-suave hover:bg-papel"
                          }`}
                        >
                          <IconeChevron
                            className={`h-3 w-3 flex-none transition-transform ${semestreAberto ? "rotate-90" : ""}`}
                          />
                          {noSemestre.semestre}º semestre
                        </button>
                        {semestreAberto &&
                          noSemestre.cursos.map((curso) => {
                            const cursoSelecionado = semestreSelecionado && curso.cursoId === selecao.cursoId;
                            return (
                              <button
                                key={curso.cursoId}
                                type="button"
                                onClick={() => selecionarCurso(noAno.ano, noSemestre.semestre, curso.cursoId)}
                                aria-current={cursoSelecionado ? "true" : undefined}
                                className={`relative flex min-h-11 w-full items-center rounded-lg py-2.5 pr-3 pl-12 text-left text-[15px] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-azul-interativo ${
                                  cursoSelecionado
                                    ? "bg-azul-suave font-semibold text-azul-interativo before:absolute before:top-2.5 before:bottom-2.5 before:left-8 before:w-[3px] before:rounded-full before:bg-azul-interativo"
                                    : "text-tinta-suave hover:bg-papel hover:text-tinta"
                                }`}
                              >
                                {curso.cursoNome}
                              </button>
                            );
                          })}
                      </div>
                    );
                  })}
              </div>
            );
          })}
        </nav>

        {/* Mesma saída da Tabela: em tela estreita a grade rola na
            horizontal em vez de cortar "Abrir" e "PDF" (CLAUDE.md §
            Interface, 360px). A frase de lista vazia fica fora da rolagem,
            senão seria cortada em 360px. */}
        <CartaoGrade
          titulo={
            abrangencia === "tudo"
              ? "Todo o arquivo"
              : abrangencia === "semestre"
                ? `Todos os cursos · ${selecao.ano}/${selecao.semestre}`
                : `${periodoAtual?.cursoNome} · ${selecao.ano}/${selecao.semestre}`
          }
          detalhe={
            periodoAtual && abrangencia ? (
              `${visiveis.length} ${visiveis.length === 1 ? "linha" : "linhas"}`
            ) : periodoAtual && (
              <>
                {totalEntregues} de {grupoAtual.length} {grupoAtual.length === 1 ? "docente entregou" : "docentes entregaram"}
                {" · "}
                {agora > periodoAtual.encerramentoSubmissao ? (
                  <>
                    período encerrado em{" "}
                    <span className="font-mono font-medium">{formatarData(periodoAtual.encerramentoSubmissao)}</span>
                  </>
                ) : (
                  "período em andamento"
                )}
              </>
            )
          }
          classeLargura="min-w-[680px]"
          rodape={
            visiveis.length === 0 && (
              <p className="px-5 py-10 text-center text-[15px] text-tinta-suave">
                {grupoAtual.length === 0
                  ? "Nenhum docente vinculado a este curso neste período."
                  : "Nenhum docente encontrado com esses filtros."}
              </p>
            )
          }
        >
          <CabecalhoGrade className={COLUNAS}>
            <span>Docente</span>
            <span>Estado final</span>
            <span className="text-right">Horas</span>
            <span>Aprovado em</span>
            <span />
          </CabecalhoGrade>

          {visiveis.map((linha) => (
            <LinhaGrade key={linha.vinculoId} className={COLUNAS}>
              <span className="text-[15px] font-medium">
                {linha.docenteNome}
                {abrangencia && (
                  <span className="block text-[13px] font-normal text-tinta-suave">
                    {linha.cursoNome} · {linha.ano}/{linha.semestre}
                  </span>
                )}
              </span>
              {linha.situacao ? (
                <SituacaoPill situacao={linha.situacao} />
              ) : (
                <Pill cor="neutro" forma="circulo-vazado">
                  Não entregue
                </Pill>
              )}
              <Horas valor={linha.horas} />
              <span className="font-mono text-[13px] text-tinta-suave">
                {linha.aprovadoEm ? formatarData(linha.aprovadoEm) : "—"}
              </span>
              <div className="flex items-center justify-end gap-1">
                {linha.relatorioId && (
                  <LinkAcao
                    href={linha.podeAvaliar ? `/avaliacao/${linha.relatorioId}` : `/relatorios/${linha.relatorioId}`}
                  >
                    Abrir
                  </LinkAcao>
                )}
                {/* Só relatório aprovado exporta (RF15) — é a única situação
                    em que autoria e aprovação da trilha estão completas. */}
                {linha.relatorioId && linha.situacao === "APROVADO" && (
                  <a href={`/api/relatorios/${linha.relatorioId}/pdf`} className={classeLinkAcao}>
                    PDF
                    <span className="sr-only"> do relatório de {linha.docenteNome}</span>
                  </a>
                )}
              </div>
            </LinhaGrade>
          ))}
        </CartaoGrade>
      </div>
    </div>
  );
}
