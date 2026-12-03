"use client";

import { useState } from "react";

// Seletores de uma barra de filtros. "" é "todos" (a primeira opção do SeletorFiltro).
export function useFiltros<K extends string>(...chaves: K[]) {
  const vazio = () => Object.fromEntries(chaves.map((chave) => [chave, ""])) as Record<K, string>;
  const [valores, setValores] = useState(vazio);
  return {
    valores,
    definir: (chave: K) => (valor: string) => setValores((atual) => ({ ...atual, [chave]: valor })),
    limpar: () => setValores(vazio()),
    ativos: Object.values(valores).some((valor) => valor !== ""),
  };
}
