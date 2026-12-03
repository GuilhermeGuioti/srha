import { cache } from "react";
import { redirect } from "next/navigation";
import { auth } from "./config";
import { prisma } from "../db";
import { Perfil, SituacaoRelatorio } from "../../generated/prisma/client";
import { resolverAvaliadorId } from "../services/workflow";

export type Sessao = { usuarioId: number };

// Só a troca da senha provisória aceita quem ainda está com ela.
type OpcoesSessao = { senhaProvisoria?: "permitir" };

type EstadoConta = "ok" | "inativo" | "sessaoAntiga" | "senhaProvisoria";

// O token vale até o próximo login, então a conta é conferida por requisição:
// usuário inativado perde o acesso na hora; senha trocada ou redefinida muda a
// versaoSessao e derruba as sessões abertas antes disso; senha provisória
// prende a pessoa na troca, em tela e em Server Action.
const estadoDaConta = cache(async (usuarioId: number, versaoSessao: number): Promise<EstadoConta> => {
  const usuario = await prisma.usuario.findUnique({
    where: { id: usuarioId },
    select: { ativo: true, versaoSessao: true, senhaProvisoria: true },
  });
  if (!usuario?.ativo) return "inativo";
  if (usuario.versaoSessao !== versaoSessao) return "sessaoAntiga";
  return usuario.senhaProvisoria ? "senhaProvisoria" : "ok";
});

export async function exigirSessao(opcoes: OpcoesSessao = {}): Promise<Sessao> {
  const sessao = await auth();
  if (!sessao?.usuarioId) {
    throw new Error("Sessão não encontrada. Faça login novamente.");
  }
  const estado = await estadoDaConta(sessao.usuarioId, sessao.versaoSessao ?? 0);
  if (estado === "inativo") {
    throw new Error("Usuário inativo. Procure a secretaria acadêmica.");
  }
  if (estado === "sessaoAntiga") {
    throw new Error("Sua senha mudou e esta sessão foi encerrada. Faça login novamente.");
  }
  if (estado === "senhaProvisoria" && opcoes.senhaProvisoria !== "permitir") {
    throw new Error("Troque a senha provisória antes de continuar.");
  }
  return { usuarioId: sessao.usuarioId };
}

// Quem este navegador está logado agora, sem estourar: é o que a tela aberta
// compara para saber se a sessão caiu ou virou de outra pessoa (VigiaSessao).
export async function contaAtual(): Promise<number | null> {
  const sessao = await auth();
  if (!sessao?.usuarioId) return null;
  const estado = await estadoDaConta(sessao.usuarioId, sessao.versaoSessao ?? 0);
  return estado === "inativo" || estado === "sessaoAntiga" ? null : sessao.usuarioId;
}

// Para pages (não Server Actions): sem sessão, manda pro /login em vez de
// estourar erro na renderização.
export async function exigirSessaoPagina(opcoes: OpcoesSessao = {}): Promise<Sessao> {
  const sessao = await auth();
  if (!sessao?.usuarioId) {
    redirect("/login");
  }
  const estado = await estadoDaConta(sessao.usuarioId, sessao.versaoSessao ?? 0);
  if (estado === "inativo") {
    redirect("/login?erro=1");
  }
  if (estado === "sessaoAntiga") {
    redirect("/login?erro=sessao");
  }
  if (estado === "senhaProvisoria" && opcoes.senhaProvisoria !== "permitir") {
    redirect("/trocar-senha");
  }
  return { usuarioId: sessao.usuarioId };
}

// Perfis e vínculos são carregados por requisição; cache() evita repetir a
// query no mesmo render (a sessão só guarda usuarioId — ver CLAUDE.md).
export const obterPerfis = cache(async (usuarioId: number): Promise<Perfil[]> => {
  const registros = await prisma.usuarioPerfil.findMany({ where: { usuarioId } });
  return registros.map((registro) => registro.perfil);
});

// O mesmo usuário é lido pelo layout (barra superior) e pela home (saudação)
// na mesma requisição.
export const obterUsuario = cache(async (usuarioId: number) => {
  return prisma.usuario.findUniqueOrThrow({ where: { id: usuarioId } });
});

export async function exigirPerfil(perfil: Perfil): Promise<Sessao> {
  const sessao = await exigirSessao();
  const perfis = await obterPerfis(sessao.usuarioId);
  if (!perfis.includes(perfil)) {
    throw new Error(`Acesso restrito ao perfil ${perfil}.`);
  }
  return sessao;
}

export type AcaoRelatorio = "editar" | "avaliar" | "visualizar";

export async function exigirAcessoAoRelatorio(
  relatorioId: number,
  acao: AcaoRelatorio,
): Promise<Sessao> {
  const sessao = await exigirSessao();
  // O id chega do cliente (argumento de Server Action ou segmento de URL) e
  // é lido aqui antes do zod da action — o que não é id não vai ao banco.
  const relatorio =
    Number.isInteger(relatorioId) && relatorioId > 0
      ? await prisma.relatorio.findUnique({ where: { id: relatorioId } })
      : null;
  if (!relatorio) {
    throw new Error("Relatório não encontrado.");
  }

  const ehAutor = relatorio.docenteId === sessao.usuarioId;
  if (ehAutor && acao !== "avaliar") {
    return sessao;
  }
  if (acao === "editar") {
    throw new Error("Apenas o autor pode editar este relatório.");
  }

  // Rascunho é visível só ao autor e à secretaria (RF07 e quadro 10 do
  // documento de requisitos): a coordenação enxerga a partir da submissão.
  const rascunhoAlheio = !ehAutor && relatorio.situacao === SituacaoRelatorio.RASCUNHO;

  if (acao === "avaliar") {
    const avaliadorId = await resolverAvaliadorId(prisma, relatorio.cursoId);
    if (avaliadorId !== sessao.usuarioId) {
      throw new Error("Apenas o avaliador responsável pode avaliar este relatório.");
    }
    if (rascunhoAlheio) {
      throw new Error("Este relatório ainda é um rascunho e só fica visível depois de enviado.");
    }
    return sessao;
  }

  const perfis = await obterPerfis(sessao.usuarioId);
  if (perfis.includes(Perfil.SECRETARIA)) {
    return sessao;
  }
  // Coordenação lê os relatórios dos cursos que coordena (quadro 3 do
  // documento de requisitos) — qualquer coordenador do curso, não só o que
  // avalia, já que o painel e o arquivo mostram o curso inteiro a todos eles.
  const coordenaOCurso = await prisma.vinculoCoordenadorCurso.findUnique({
    where: { coordenadorId_cursoId: { coordenadorId: sessao.usuarioId, cursoId: relatorio.cursoId } },
  });
  if (!coordenaOCurso) {
    throw new Error("Sem permissão para visualizar este relatório.");
  }
  if (rascunhoAlheio) {
    throw new Error("Este relatório ainda é um rascunho e só fica visível depois de enviado.");
  }
  return sessao;
}
