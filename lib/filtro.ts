// Comparação das buscas e filtros das listas: sem diferenciar caixa nem acento
// ("administracao" acha "Administração").
export function normalizarTexto(texto: string): string {
  return texto.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().trim();
}

// `busca` já normalizada (useBusca); vazia casa com tudo.
export function contem(busca: string, ...textos: string[]): boolean {
  return busca === "" || textos.some((texto) => normalizarTexto(texto).includes(busca));
}

// Opções de um seletor tiradas das próprias linhas: só aparece o que existe.
export function opcoesUnicas<T>(
  linhas: T[],
  opcao: (linha: T) => { valor: string | number; rotulo: string },
): { valor: string; rotulo: string }[] {
  const porValor = new Map(linhas.map(opcao).map((o) => [String(o.valor), o.rotulo]));
  return [...porValor]
    .map(([valor, rotulo]) => ({ valor, rotulo }))
    .sort((a, b) => a.rotulo.localeCompare(b.rotulo, "pt-BR", { numeric: true }));
}
