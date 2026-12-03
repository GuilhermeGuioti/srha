"use server";

import { signOut } from "./config";
import { contaAtual } from "./guards";

export async function acaoSair(): Promise<void> {
  await signOut({ redirectTo: "/login" });
}

// Só lê, não revalida: devolve apenas o id da própria sessão de quem chama.
export async function acaoContaAtual(): Promise<number | null> {
  return contaAtual();
}
