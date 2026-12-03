"use client";

import { useState, useTransition, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { Modal } from "../../../../../components/Modal";
import { BotaoPrimario } from "../../../../../components/BotaoPrimario";
import { BotaoSecundario } from "../../../../../components/BotaoSecundario";
import { Campo, classeCampo, classeCampoSelect } from "../../../../../components/Campo";
import { Tabela } from "../../../../../components/Tabela";
import { CabecalhoAdmin } from "../../../../../components/CabecalhoAdmin";
import { AbasFiltro } from "../../../../../components/AbasFiltro";
import { SeletorFiltro } from "../../../../../components/SeletorFiltro";
import { LimparFiltros } from "../../../../../components/LimparFiltros";
import { useFiltros } from "../../../../../lib/hooks/useFiltros";
import { opcoesUnicas } from "../../../../../lib/filtro";
import { AcaoTabela } from "../../../../../components/AcaoTabela";
import { IconeEditar } from "../../../../../components/Icones";
import { MensagemErro } from "../../../../../components/MensagemErro";
import { ModalRenovacao } from "../../../../../components/ModalRenovacao";
import type { PreviaRenovacao } from "../../../../../lib/services/vinculos";
import {
  SituacaoPeriodoPill,
  situacaoPeriodo,
  type ChaveSituacaoPeriodo,
} from "../../../../../components/SituacaoPeriodo";
import { formatarDataHora } from "../../../../../lib/formato";
import { acaoCriarPeriodo, acaoAtualizarPeriodo } from "./acoes";
import { acaoPreviaRenovacao, acaoRenovarVinculos } from "../vinculos/acoes";

type PeriodoLinha = {
  id: number;
  ano: number;
  semestre: number;
  aberturaSubmissao: string;
  encerramentoSubmissao: string;
};

// datetime-local não aceita ISO com timezone — formata em horário local.
function paraCampoData(iso: string): string {
  const data = new Date(iso);
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${data.getFullYear()}-${pad(data.getMonth() + 1)}-${pad(data.getDate())}T${pad(data.getHours())}:${pad(data.getMinutes())}`;
}

export function ListaPeriodos({ periodos }: { periodos: PeriodoLinha[] }) {
  const router = useRouter();
  const [modalAberto, setModalAberto] = useState(false);
  const [periodoEmEdicao, setPeriodoEmEdicao] = useState<PeriodoLinha | null>(null);
  const [ano, setAno] = useState(new Date().getFullYear());
  const [semestre, setSemestre] = useState(1);
  const [abertura, setAbertura] = useState("");
  const [encerramento, setEncerramento] = useState("");
  const [erro, setErro] = useState<string | null>(null);
  const [pendente, startTransition] = useTransition();
  const [aba, setAba] = useState<ChaveSituacaoPeriodo | "TODOS">("TODOS");
  // Período recém-criado com docentes no anterior a renovar.
  const [renovacao, setRenovacao] = useState<{ periodoId: number; previa: PreviaRenovacao } | null>(null);

  const filtros = useFiltros("ano", "semestre");
  const { ano: anoFiltro, semestre: semestreFiltro } = filtros.valores;
  const filtrados = periodos.filter(
    (periodo) =>
      (!anoFiltro || periodo.ano === Number(anoFiltro)) &&
      (!semestreFiltro || periodo.semestre === Number(semestreFiltro)),
  );
  const visiveis = filtrados.filter((periodo) => aba === "TODOS" || situacaoPeriodo(periodo) === aba);
  const contagem = (chave: ChaveSituacaoPeriodo) =>
    filtrados.filter((periodo) => situacaoPeriodo(periodo) === chave).length;

  function abrirNovo() {
    setPeriodoEmEdicao(null);
    setAno(new Date().getFullYear());
    setSemestre(1);
    setAbertura("");
    setEncerramento("");
    setErro(null);
    setModalAberto(true);
  }

  function abrirEdicao(periodo: PeriodoLinha) {
    setPeriodoEmEdicao(periodo);
    setAno(periodo.ano);
    setSemestre(periodo.semestre);
    setAbertura(paraCampoData(periodo.aberturaSubmissao));
    setEncerramento(paraCampoData(periodo.encerramentoSubmissao));
    setErro(null);
    setModalAberto(true);
  }

  function salvar(evento: FormEvent) {
    evento.preventDefault();
    setErro(null);
    const dados = {
      ano,
      semestre,
      aberturaSubmissao: new Date(abertura),
      encerramentoSubmissao: new Date(encerramento),
    };
    startTransition(async () => {
      const resultado = periodoEmEdicao
        ? await acaoAtualizarPeriodo(periodoEmEdicao.id, dados)
        : await acaoCriarPeriodo(dados);
      if (!resultado.ok) {
        setErro(resultado.erro);
        return;
      }
      setModalAberto(false);
      router.refresh();
      // Período novo nasce sem docente: se o anterior tem quem renovar, a
      // renovação já abre. Sem nada a trazer (primeiro período, por exemplo),
      // não abre nada.
      if (!periodoEmEdicao && resultado.dados) {
        const previa = await acaoPreviaRenovacao(resultado.dados.id);
        if (previa.ok && previa.dados.cursos.length > 0) {
          setRenovacao({ periodoId: resultado.dados.id, previa: previa.dados });
        }
      }
    });
  }

  return (
    <div className="flex flex-col gap-5">
      <CabecalhoAdmin
        titulo="Períodos letivos"
        subtitulo={
          <p className="text-[15px] text-tinta-suave">
            Cada período define a janela em que os docentes podem submeter o relatório.
          </p>
        }
        acao={
          <BotaoPrimario onClick={abrirNovo} icone>
            Novo período
          </BotaoPrimario>
        }
      />

      <div className="flex flex-wrap gap-2">
        <SeletorFiltro
          id="filtro-ano-periodo"
          rotuloAcessivel="Filtrar por ano"
          valor={anoFiltro}
          onChange={filtros.definir("ano")}
          todos="Todos os anos"
          opcoes={opcoesUnicas(periodos, (p) => ({ valor: p.ano, rotulo: String(p.ano) })).reverse()}
        />
        <SeletorFiltro
          id="filtro-semestre-periodo"
          rotuloAcessivel="Filtrar por semestre"
          valor={semestreFiltro}
          onChange={filtros.definir("semestre")}
          todos="Os dois semestres"
          opcoes={[
            { valor: 1, rotulo: "1º semestre" },
            { valor: 2, rotulo: "2º semestre" },
          ]}
        />
        <LimparFiltros ativo={filtros.ativos} onLimpar={filtros.limpar} />
        <AbasFiltro
          aba={aba}
          onMudar={setAba}
          opcoes={[
            { valor: "TODOS", rotulo: "Todos", contagem: filtrados.length },
            { valor: "AGENDADO", rotulo: "Agendados", contagem: contagem("AGENDADO") },
            { valor: "ABERTO", rotulo: "Abertos", contagem: contagem("ABERTO") },
            { valor: "ENCERRADO", rotulo: "Encerrados", contagem: contagem("ENCERRADO") },
          ]}
        />
      </div>

      <Tabela<PeriodoLinha>
        minWidthPx={560}
        reiniciarEm={JSON.stringify([filtros.valores, aba])}
        linhas={visiveis}
        chave={(periodo) => periodo.id}
        vazio={periodos.length === 0 ? "Nenhum período letivo cadastrado." : "Nenhum período com esses filtros."}
        colunas={[
          {
            cabecalho: "Período",
            classeCelula: "font-mono font-semibold tabular-nums",
            render: (periodo) => `${periodo.ano}/${periodo.semestre}`,
          },
          {
            cabecalho: "Abertura",
            classeCelula: "font-mono font-medium tabular-nums text-tinta-suave",
            render: (periodo) => formatarDataHora(new Date(periodo.aberturaSubmissao)),
          },
          {
            cabecalho: "Encerramento",
            classeCelula: "font-mono font-medium tabular-nums",
            render: (periodo) => formatarDataHora(new Date(periodo.encerramentoSubmissao)),
          },
          {
            cabecalho: "Situação",
            render: (periodo) => <SituacaoPeriodoPill periodo={periodo} />,
          },
          {
            cabecalho: "",
            alinhado: "direita",
            render: (periodo) => (
              <AcaoTabela
                rotulo={`Editar período ${periodo.ano}/${periodo.semestre}`}
                onClick={() => abrirEdicao(periodo)}
              >
                <IconeEditar className="h-[18px] w-[18px]" />
              </AcaoTabela>
            ),
          },
        ]}
      />

      <Modal
        aberto={modalAberto}
        eyebrow="ADMINISTRAÇÃO · PERÍODOS"
        titulo={periodoEmEdicao ? "Editar período" : "Novo período"}
        descricao={
          periodoEmEdicao
            ? "Fora da janela entre abertura e encerramento, a submissão do relatório é bloqueada."
            : "Fora da janela entre abertura e encerramento, a submissão do relatório é bloqueada. Ao salvar, você confere os docentes do período anterior que continuam neste."
        }
        onFechar={() => setModalAberto(false)}
        rodape={
          <>
            <BotaoSecundario onClick={() => setModalAberto(false)}>Cancelar</BotaoSecundario>
            <BotaoPrimario type="submit" form="form-periodo" disabled={pendente}>
              {pendente ? "Salvando…" : "Salvar período"}
            </BotaoPrimario>
          </>
        }
      >
        <form id="form-periodo" onSubmit={salvar} className="flex flex-col gap-4">
          {erro && <MensagemErro>{erro}</MensagemErro>}
          <div className="flex gap-4">
            <Campo rotulo="Ano" htmlFor="ano-periodo" className="flex-1">
              <input
                id="ano-periodo"
                type="number"
                value={ano}
                onChange={(evento) => setAno(Number(evento.target.value))}
                required
                className={`${classeCampo} font-mono tabular-nums`}
              />
            </Campo>
            <Campo rotulo="Semestre" htmlFor="semestre-periodo" className="flex-1">
              <select
                id="semestre-periodo"
                value={semestre}
                onChange={(evento) => setSemestre(Number(evento.target.value))}
                className={classeCampoSelect}
              >
                <option value={1}>1</option>
                <option value={2}>2</option>
              </select>
            </Campo>
          </div>
          <Campo rotulo="Abertura da submissão" htmlFor="abertura-periodo">
            <input
              id="abertura-periodo"
              type="datetime-local"
              value={abertura}
              onChange={(evento) => setAbertura(evento.target.value)}
              required
              className={classeCampo}
            />
          </Campo>
          <Campo rotulo="Encerramento da submissão" htmlFor="encerramento-periodo">
            <input
              id="encerramento-periodo"
              type="datetime-local"
              value={encerramento}
              onChange={(evento) => setEncerramento(evento.target.value)}
              required
              className={classeCampo}
            />
          </Campo>
        </form>
      </Modal>

      {renovacao && (
        <ModalRenovacao
          eyebrow="ADMINISTRAÇÃO · PERÍODOS"
          onFechar={() => setRenovacao(null)}
          periodoId={renovacao.periodoId}
          previaInicial={renovacao.previa}
          carregarPrevia={acaoPreviaRenovacao}
          renovar={acaoRenovarVinculos}
        />
      )}
    </div>
  );
}
