// Horário de um item de atividade: início e fim em passos de meia hora, no
// mesmo dia. Gravado como "14:00–17:00"; as horas do item saem daqui, ninguém
// as digita. Usado pela tela e pelo serviço, para os dois calcularem igual.

// "00:00" a "23:30".
export const OPCOES_HORARIO: string[] = Array.from(
  { length: 48 },
  (_, i) => `${String(Math.floor(i / 2)).padStart(2, "0")}:${i % 2 ? "30" : "00"}`,
);

export type Intervalo = { inicio: string; fim: string };

export function montarHorario(inicio: string, fim: string): string {
  return `${inicio}–${fim}`;
}

// Null para o que não é um intervalo válido, inclusive texto livre antigo e fim
// antes (ou igual) ao início. Aceita hífen, usado em registros anteriores.
export function lerHorario(horario: string): Intervalo | null {
  const [inicio, fim, ...resto] = horario.split(/[–-]/);
  if (resto.length > 0 || !OPCOES_HORARIO.includes(inicio) || !OPCOES_HORARIO.includes(fim)) return null;
  // "HH:MM" com zero à esquerda compara certo como texto.
  return fim > inicio ? { inicio, fim } : null;
}

export function horasDoIntervalo({ inicio, fim }: Intervalo): number {
  return (OPCOES_HORARIO.indexOf(fim) - OPCOES_HORARIO.indexOf(inicio)) / 2;
}

// Encostar (14–17 e 17–18) não é sobrepor.
export function sobrepoem(a: Intervalo, b: Intervalo): boolean {
  return a.inicio < b.fim && b.inicio < a.fim;
}
