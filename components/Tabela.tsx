"use client";

import { Fragment, useState, type Key, type ReactNode } from "react";
import { LINHAS_POR_PAGINA, Paginacao } from "./Paginacao";
import { TabelaAdmin } from "./TabelaAdmin";
import { LinhaVazia } from "./LinhaVazia";

export type ColunaTabela<T> = {
  cabecalho: ReactNode;
  alinhado?: "direita";
  classeCelula?: string;
  largura?: string;
  render: (linha: T) => ReactNode;
};

export function Tabela<T>({
  colunas,
  linhas,
  chave,
  minWidthPx,
  vazio,
  linhaExtra,
  reiniciarEm,
}: {
  colunas: ColunaTabela<T>[];
  linhas: T[];
  chave: (linha: T) => Key;
  minWidthPx: number;
  vazio: ReactNode;
  linhaExtra?: (linha: T) => ReactNode;
  // Os filtros em vigor, num texto: mudou, a lista volta à primeira página.
  reiniciarEm: string;
}) {
  const [posicao, setPosicao] = useState({ pagina: 1, reiniciarEm });
  if (posicao.reiniciarEm !== reiniciarEm) setPosicao({ pagina: 1, reiniciarEm });
  // Remover a última linha da última página recua uma.
  const pagina = Math.min(posicao.pagina, Math.max(1, Math.ceil(linhas.length / LINHAS_POR_PAGINA)));
  const daPagina = linhas.slice((pagina - 1) * LINHAS_POR_PAGINA, pagina * LINHAS_POR_PAGINA);

  const layoutFixo = colunas.some((coluna) => coluna.largura);

  return (
    <div className="flex flex-col gap-3">
    <TabelaAdmin minWidthPx={minWidthPx} layoutFixo={layoutFixo}>
      <thead>
        <tr className="border-b border-borda bg-superficie-sutil text-[13px] text-tinta-suave">
          {colunas.map((coluna, indice) => (
            <th
              key={indice}
              scope="col"
              style={coluna.largura ? { width: coluna.largura } : undefined}
              className={`px-4 py-3 font-semibold ${coluna.alinhado === "direita" ? "text-right" : ""}`}
            >
              {coluna.cabecalho}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {linhas.length === 0 && <LinhaVazia colSpan={colunas.length}>{vazio}</LinhaVazia>}
        {daPagina.map((linha) => (
          <Fragment key={chave(linha)}>
            <tr className="border-b border-borda/70 transition-colors last:border-0 hover:bg-superficie-sutil">
              {colunas.map((coluna, indice) => (
                <td
                  key={indice}
                  className={`px-4 py-3 ${coluna.alinhado === "direita" ? "text-right" : ""} ${coluna.classeCelula ?? ""}`}
                >
                  {coluna.render(linha)}
                </td>
              ))}
            </tr>
            {linhaExtra?.(linha)}
          </Fragment>
        ))}
      </tbody>
    </TabelaAdmin>
      <Paginacao pagina={pagina} total={linhas.length} onMudar={(nova) => setPosicao({ pagina: nova, reiniciarEm })} />
    </div>
  );
}
