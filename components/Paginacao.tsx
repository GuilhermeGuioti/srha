import { BotaoSecundario } from "./BotaoSecundario";

export const LINHAS_POR_PAGINA = 20;

// Rodapé de lista longa. Some quando tudo cabe numa página.
export function Paginacao({
  pagina,
  total,
  onMudar,
}: {
  pagina: number;
  total: number;
  onMudar: (pagina: number) => void;
}) {
  if (total <= LINHAS_POR_PAGINA) return null;
  const paginas = Math.ceil(total / LINHAS_POR_PAGINA);
  const primeira = (pagina - 1) * LINHAS_POR_PAGINA + 1;
  const ultima = Math.min(pagina * LINHAS_POR_PAGINA, total);

  return (
    <nav aria-label="Paginação" className="flex flex-wrap items-center justify-between gap-3">
      <p aria-live="polite" className="text-[13px] text-tinta-suave">
        <span className="font-mono tabular-nums">
          {primeira}–{ultima}
        </span>{" "}
        de <span className="font-mono tabular-nums">{total}</span>
      </p>
      <div className="flex items-center gap-3">
        <BotaoSecundario onClick={() => onMudar(pagina - 1)} disabled={pagina === 1}>
          Anterior
        </BotaoSecundario>
        <span className="font-mono text-[13px] tabular-nums text-tinta-suave">
          {pagina}/{paginas}
        </span>
        <BotaoSecundario onClick={() => onMudar(pagina + 1)} disabled={pagina === paginas}>
          Próxima
        </BotaoSecundario>
      </div>
    </nav>
  );
}
