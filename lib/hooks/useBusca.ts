"use client";

import { useState } from "react";
import { normalizarTexto } from "../filtro";

// Estado de busca por texto livre — repetia em toda lista filtrável
// (compare com `contem`, de lib/filtro). O componente só usa `normalizado`
// pra filtrar e `valor`/`definir` pra ligar no CampoBusca.
export function useBusca() {
  const [valor, definir] = useState("");
  return { valor, definir, normalizado: normalizarTexto(valor) };
}
