"use client";

import { useId, useRef, useState, useTransition, type FormEvent } from "react";
import type { DiaSemana } from "../../../../../generated/prisma/enums";
import { useRouter } from "next/navigation";
import { BotaoPrimario } from "../../../../../components/BotaoPrimario";
import { BotaoSecundario } from "../../../../../components/BotaoSecundario";
import { Campo, classeCampo, classeCampoSelect } from "../../../../../components/Campo";
import { AcaoTabela } from "../../../../../components/AcaoTabela";
import { classeTituloSecao } from "../../../../../components/CabecalhoAdmin";
import { IconeMais, IconeRemover } from "../../../../../components/Icones";
import { MensagemErro } from "../../../../../components/MensagemErro";
import { formatarHoras, ROTULO_DIA_SEMANA } from "../../../../../lib/formato";
import { horasDoIntervalo, lerHorario, montarHorario, OPCOES_HORARIO } from "../../../../../lib/horario";
import { acaoSalvarItens, acaoSubmeter } from "../acoes";

const DIAS = Object.entries(ROTULO_DIA_SEMANA);

export type LinhaItem = {
  tipoAtividadeId: number;
  horas: number;
  diaSemana: string;
  horario: string;
  descricao: string;
};

type Tipo = { id: number; descricao: string };

// Campos como os <select> os guardam; vazio é "ainda não escolhido".
type Rascunho = { chave: number; tipoAtividadeId: string; diaSemana: string; inicio: string; fim: string; descricao: string };

let proximaChave = 0;

// Bloco de cada item, igual em leitura e em edição — só a última coluna (o
// botão de remover) muda.
const classeItem = "grid grid-cols-1 gap-3.5 rounded-2xl border border-borda bg-superficie-sutil p-4 sm:p-5";

function horasDoRascunho({ inicio, fim }: Rascunho): number {
  const intervalo = lerHorario(montarHorario(inicio, fim));
  return intervalo ? horasDoIntervalo(intervalo) : 0;
}

function paraRascunho(item: LinhaItem): Rascunho {
  // Horário antigo, digitado fora do formato, volta em branco para ser escolhido.
  const intervalo = lerHorario(item.horario);
  return {
    chave: proximaChave++,
    tipoAtividadeId: String(item.tipoAtividadeId),
    diaSemana: item.diaSemana,
    inicio: intervalo?.inicio ?? "",
    fim: intervalo?.fim ?? "",
    descricao: item.descricao,
  };
}

export function FormularioRelatorio({
  relatorioId,
  itensIniciais,
  tipos,
  somenteLeitura,
  atualizadoEm,
}: {
  relatorioId: number;
  itensIniciais: LinhaItem[];
  tipos: Tipo[];
  somenteLeitura: boolean;
  atualizadoEm: string;
}) {
  const router = useRouter();
  const idBase = useId();
  const [itens, setItens] = useState<Rascunho[]>(() => itensIniciais.map(paraRascunho));
  const [erro, setErro] = useState<string | null>(null);
  const [pendente, startTransition] = useTransition();
  // useRef e não useState: o handler de submit roda no mesmo tick do clique.
  const vaiEnviar = useRef(false);

  // Em leitura valem as horas gravadas, que podem não vir de um intervalo.
  const total = somenteLeitura
    ? itensIniciais.reduce((soma, item) => soma + item.horas, 0)
    : itens.reduce((soma, item) => soma + horasDoRascunho(item), 0);

  function alterar(chave: number, campo: keyof Rascunho, valor: string) {
    setItens((atuais) =>
      atuais.map((item) => (item.chave === chave ? { ...item, [campo]: valor } : item)),
    );
  }

  // Início que alcança o fim apaga o fim: o intervalo nunca fica invertido.
  function alterarInicio(chave: number, inicio: string) {
    setItens((atuais) =>
      atuais.map((item) =>
        item.chave === chave ? { ...item, inicio, fim: item.fim > inicio ? item.fim : "" } : item,
      ),
    );
  }

  function adicionarLinha() {
    setItens((atuais) => [
      ...atuais,
      {
        chave: proximaChave++,
        tipoAtividadeId: String(tipos[0]?.id ?? ""),
        diaSemana: DIAS[0][0],
        inicio: "",
        fim: "",
        descricao: "",
      },
    ]);
  }

  function salvar(evento: FormEvent) {
    evento.preventDefault();
    setErro(null);
    const enviar = vaiEnviar.current;

    startTransition(async () => {
      const resultado = await acaoSalvarItens(
        relatorioId,
        itens.map((item) => ({
          tipoAtividadeId: Number(item.tipoAtividadeId),
          diaSemana: item.diaSemana,
          horario: montarHorario(item.inicio, item.fim),
          descricao: item.descricao,
        })),
      );
      if (!resultado.ok) {
        setErro(resultado.erro);
        return;
      }
      if (enviar) {
        const envio = await acaoSubmeter(relatorioId);
        if (!envio.ok) {
          setErro(envio.erro);
          return;
        }
      }
      router.refresh();
    });
  }

  if (somenteLeitura) {
    return (
      <section className="flex flex-col gap-3">
        <CabecalhoItens quantidade={itensIniciais.length} />
        {itensIniciais.map((item, indice) => (
          <div key={indice} className={`${classeItem} sm:grid-cols-[1.1fr_.8fr_.9fr_.6fr]`}>
            <ValorLido rotulo="Tipo de atividade">
              {tipos.find((tipo) => tipo.id === item.tipoAtividadeId)?.descricao ?? "—"}
            </ValorLido>
            <ValorLido rotulo="Dia da semana">
              {ROTULO_DIA_SEMANA[item.diaSemana as DiaSemana] ?? item.diaSemana}
            </ValorLido>
            <ValorLido rotulo="Horário" mono>
              {item.horario}
            </ValorLido>
            <ValorLido rotulo="Horas" mono>
              {formatarHoras(item.horas)}
            </ValorLido>
            <ValorLido rotulo="Descrição da atividade" className="sm:col-span-full">
              {item.descricao}
            </ValorLido>
          </div>
        ))}
        <TotalHoras total={total} />
      </section>
    );
  }

  return (
    <form onSubmit={salvar} className="flex flex-col gap-3">
      <CabecalhoItens quantidade={itens.length} />

      {itens.map((item) => (
        <div
          key={item.chave}
          className={`${classeItem} sm:grid-cols-[1.1fr_.8fr_.6fr_.6fr_.4fr_auto]`}
        >
          <Campo rotulo="Tipo de atividade" htmlFor={`${idBase}-tipo-${item.chave}`}>
            <select
              id={`${idBase}-tipo-${item.chave}`}
              value={item.tipoAtividadeId}
              onChange={(evento) => alterar(item.chave, "tipoAtividadeId", evento.target.value)}
              required
              className={classeCampoSelect}
            >
              {tipos.map((tipo) => (
                <option key={tipo.id} value={tipo.id}>
                  {tipo.descricao}
                </option>
              ))}
            </select>
          </Campo>
          <Campo rotulo="Dia da semana" htmlFor={`${idBase}-dia-${item.chave}`}>
            <select
              id={`${idBase}-dia-${item.chave}`}
              value={item.diaSemana}
              onChange={(evento) => alterar(item.chave, "diaSemana", evento.target.value)}
              className={classeCampoSelect}
            >
              {DIAS.map(([valor, rotulo]) => (
                <option key={valor} value={valor}>
                  {rotulo}
                </option>
              ))}
            </select>
          </Campo>
          <Campo rotulo="Início" htmlFor={`${idBase}-inicio-${item.chave}`}>
            <select
              id={`${idBase}-inicio-${item.chave}`}
              value={item.inicio}
              onChange={(evento) => alterarInicio(item.chave, evento.target.value)}
              required
              className={`${classeCampoSelect} font-mono tabular-nums`}
            >
              <option value="" disabled>
                --:--
              </option>
              {/* O último horário não abre intervalo: não há fim depois dele. */}
              {OPCOES_HORARIO.slice(0, -1).map((hora) => (
                <option key={hora} value={hora}>
                  {hora}
                </option>
              ))}
            </select>
          </Campo>
          <Campo rotulo="Fim" htmlFor={`${idBase}-fim-${item.chave}`}>
            <select
              id={`${idBase}-fim-${item.chave}`}
              value={item.fim}
              onChange={(evento) => alterar(item.chave, "fim", evento.target.value)}
              required
              className={`${classeCampoSelect} font-mono tabular-nums`}
            >
              <option value="" disabled>
                --:--
              </option>
              {OPCOES_HORARIO.filter((hora) => hora > item.inicio).map((hora) => (
                <option key={hora} value={hora}>
                  {hora}
                </option>
              ))}
            </select>
          </Campo>
          {/* Calculado do horário, por isso não é campo. */}
          <ValorLido rotulo="Horas" mono>
            {horasDoRascunho(item) ? formatarHoras(horasDoRascunho(item)) : "—"}
          </ValorLido>
          <div className="flex items-end sm:pb-0.5">
            <AcaoTabela
              cor="devolvido"
              rotulo="Remover item de atividade"
              onClick={() => setItens((atuais) => atuais.filter((outro) => outro.chave !== item.chave))}
            >
              <IconeRemover className="h-[18px] w-[18px]" />
            </AcaoTabela>
          </div>
          <Campo
            rotulo="Descrição da atividade"
            htmlFor={`${idBase}-descricao-${item.chave}`}
            className="sm:col-span-full"
          >
            <textarea
              id={`${idBase}-descricao-${item.chave}`}
              value={item.descricao}
              onChange={(evento) => alterar(item.chave, "descricao", evento.target.value)}
              required
              rows={3}
              className={`${classeCampo} resize-y py-2.5`}
            />
          </Campo>
        </div>
      ))}

      <button
        type="button"
        onClick={adicionarLinha}
        className="flex min-h-12 w-full items-center justify-center gap-2 rounded-2xl border-2 border-dashed border-azul-borda bg-superficie px-4 text-[15px] font-semibold text-azul-interativo transition-colors hover:border-azul-interativo hover:bg-azul-suave focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-azul-interativo"
      >
        <IconeMais className="h-[18px] w-[18px]" />
        Adicionar item de atividade
      </button>

      <TotalHoras total={total} />

      {erro && <MensagemErro>{erro}</MensagemErro>}

      <div className="flex flex-wrap items-center justify-between gap-4 border-t border-borda pt-6">
        <span className="text-[13px] text-tinta-suave">
          Última alteração às <span className="font-mono font-medium">{atualizadoEm}</span>
        </span>
        <div className="flex flex-wrap gap-3">
          <BotaoSecundario type="submit" disabled={pendente} onClick={() => (vaiEnviar.current = false)}>
            {pendente ? "Salvando…" : "Salvar rascunho"}
          </BotaoSecundario>
          <BotaoPrimario
            type="submit"
            disabled={pendente || itens.length === 0}
            onClick={() => (vaiEnviar.current = true)}
          >
            Enviar para avaliação
          </BotaoPrimario>
        </div>
      </div>
    </form>
  );
}

function CabecalhoItens({ quantidade }: { quantidade: number }) {
  return (
    <div className="flex items-center justify-between gap-4">
      <h2 className={classeTituloSecao}>Itens de atividade</h2>
      <span className="rounded-full bg-papel px-2.5 py-1 text-[13px] font-semibold text-tinta-suave">
        {quantidade === 1 ? "1 item" : `${quantidade} itens`}
      </span>
    </div>
  );
}

function TotalHoras({ total }: { total: number }) {
  return (
    <div className="mt-3 flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-azul-borda bg-azul-suave px-5 py-5 sm:px-6">
      <div>
        <div className="text-[15px] font-bold text-azul-interativo">Total de horas atividades</div>
        <div className="mt-1 text-[13px] text-tinta-suave">Atualiza a cada alteração nos itens</div>
      </div>
      <div className="font-mono text-5xl font-semibold tabular-nums text-azul-interativo">
        {formatarHoras(total)}
      </div>
    </div>
  );
}

function ValorLido({
  rotulo,
  mono,
  className,
  children,
}: {
  rotulo: string;
  mono?: boolean;
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <div className={`flex flex-col gap-1.5 ${className ?? ""}`}>
      <span className="text-[13px] font-semibold text-tinta-suave">{rotulo}</span>
      <span
        className={`flex min-h-11 items-center whitespace-pre-line rounded-lg border border-borda bg-superficie px-3 py-2.5 text-[15px] ${mono ? "font-mono font-medium tabular-nums" : ""}`}
      >
        {children}
      </span>
    </div>
  );
}
