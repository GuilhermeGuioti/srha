import { prisma } from "../db";
import { DiaSemana, Prisma, SituacaoRelatorio } from "../../generated/prisma/client";
import { horasDoIntervalo, lerHorario, montarHorario, sobrepoem, type Intervalo } from "../horario";
import { ROTULO_DIA_SEMANA } from "../formato";
import { exigirDentroDoPrazo, travarRelatorio } from "./workflow";

export type DadosItem = {
  tipoAtividadeId: number;
  diaSemana: DiaSemana;
  horario: string;
  descricao: string;
};

async function exigirRelatorioEditavel(cliente: Prisma.TransactionClient, relatorioId: number) {
  // Sem a trava, salvar e enviar ao mesmo tempo (duas abas) trocava os itens
  // de um relatório que já tinha saído para a coordenação.
  await travarRelatorio(cliente, relatorioId);
  const relatorio = await cliente.relatorio.findUnique({ where: { id: relatorioId }, include: { periodo: true } });
  if (!relatorio) {
    throw new Error("Relatório não encontrado.");
  }
  // A máquina de estados não tem transição de edição a partir de
  // AGUARDANDO_AVALIACAO: o que o coordenador abre é o que o docente enviou.
  if (
    relatorio.situacao !== SituacaoRelatorio.RASCUNHO &&
    relatorio.situacao !== SituacaoRelatorio.DEVOLVIDO_PARA_AJUSTE
  ) {
    throw new Error(`Não é possível alterar os itens de um relatório em situação ${relatorio.situacao}.`);
  }
  // Rascunho só se edita na janela do período; devolvido, até o prazo
  // estendido da devolução (ver prazoDeEntrega).
  await exigirDentroDoPrazo(cliente, relatorio);
  return relatorio;
}

// Tipo inativado sai das opções, mas item que já o usava neste relatório
// continua valendo — a mesma regra do <select> da tela, repetida aqui porque a
// Server Action é chamável sem passar por ela.
async function exigirTiposPermitidos(cliente: Prisma.TransactionClient, relatorioId: number, itens: DadosItem[]) {
  const ids = [...new Set(itens.map((item) => item.tipoAtividadeId))];
  const permitidos = await cliente.tipoAtividade.count({
    where: { id: { in: ids }, OR: [{ ativo: true }, { itens: { some: { relatorioId } } }] },
  });
  if (permitidos !== ids.length) {
    throw new Error("Tipo de atividade inativo ou inexistente. Escolha outro tipo para o item.");
  }
}

// Cada horário precisa ser um intervalo válido, e dois itens do relatório não
// podem ocupar o mesmo tempo no mesmo dia da semana.
function lerIntervalos(itens: DadosItem[]): Intervalo[] {
  const lidos: Intervalo[] = [];
  itens.forEach((item, indice) => {
    const intervalo = lerHorario(item.horario);
    if (!intervalo) {
      throw new Error("Escolha o início e o fim de cada atividade, com o fim depois do início.");
    }
    const conflito = lidos.find(
      (outro, i) => itens[i].diaSemana === item.diaSemana && sobrepoem(outro, intervalo),
    );
    if (conflito) {
      throw new Error(
        `Há horários sobrepostos em ${ROTULO_DIA_SEMANA[item.diaSemana]}: ` +
          `${montarHorario(conflito.inicio, conflito.fim)} e ${montarHorario(intervalo.inicio, intervalo.fim)}.`,
      );
    }
    lidos[indice] = intervalo;
  });
  return lidos;
}

/**
 * Grava a lista inteira de itens do relatório: o que o docente vê na tela é o
 * que fica no banco. Substituir tudo evita rastrear id de linha na interface —
 * itens não são referenciados por nada além do próprio relatório.
 * As horas de cada item saem do horário, e `cargaHorariaTotal` é recalculada na
 * mesma transação — o cliente não envia nenhum dos dois.
 */
export async function salvarItens(relatorioId: number, itens: DadosItem[]): Promise<void> {
  const intervalos = lerIntervalos(itens);
  const horas = intervalos.map(horasDoIntervalo);
  // Sem sobreposição, o total cabe com folga no Decimal(6,2): seis dias de 24 h.
  const total = horas.reduce((soma, valor) => soma + valor, 0);
  await prisma.$transaction(async (tx) => {
    await exigirRelatorioEditavel(tx, relatorioId);
    await exigirTiposPermitidos(tx, relatorioId, itens);
    await tx.itemAtividade.deleteMany({ where: { relatorioId } });
    await tx.itemAtividade.createMany({
      data: itens.map((item, indice) => ({
        relatorioId,
        ...item,
        horario: montarHorario(intervalos[indice].inicio, intervalos[indice].fim),
        horas: horas[indice],
      })),
    });
    await tx.relatorio.update({
      where: { id: relatorioId },
      data: { cargaHorariaTotal: total },
    });
  });
}
