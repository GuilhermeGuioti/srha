import { contem, normalizarTexto, opcoesUnicas } from "../../filtro";

it("busca ignora caixa e acento", () => {
  expect(contem(normalizarTexto(" administracao "), "ADM", "Administração")).toBe(true);
  expect(contem(normalizarTexto("Cláudia"), "claudia@exemplo.br")).toBe(true);
  expect(contem(normalizarTexto("direito"), "Administração")).toBe(false);
  expect(contem("", "qualquer")).toBe(true);
});

it("opções de filtro saem sem repetição e em ordem", () => {
  expect(opcoesUnicas(["Direito", "Árvore", "Direito"], (n) => ({ valor: n, rotulo: n }))).toEqual([
    { valor: "Árvore", rotulo: "Árvore" },
    { valor: "Direito", rotulo: "Direito" },
  ]);
});
