import { BotaoSecundario } from "./BotaoSecundario";

export function LimparFiltros({ ativo, onLimpar }: { ativo: boolean; onLimpar: () => void }) {
  return ativo ? <BotaoSecundario onClick={onLimpar}>Limpar filtros</BotaoSecundario> : null;
}
