"use client";

import { classeBotaoPrimario } from "../../../components/BotaoPrimario";
import { BotaoSecundario } from "../../../components/BotaoSecundario";
import { classeCartao } from "../../../components/Cartao";

// Rede de proteção das telas: o que escapar vira aviso com saída, dentro da
// barra. A mensagem do erro não chega em produção, por isso o texto é geral.
export default function ErroDaTela({ retry }: { error: Error; retry: () => void }) {
  return (
    <div role="alert" className={`px-6 py-12 text-center ${classeCartao}`}>
      <h1 className="text-[22px] font-extrabold tracking-tight">Não foi possível abrir esta tela</h1>
      <p className="mx-auto mt-2 max-w-md text-[15px] leading-relaxed text-pretty text-tinta-suave">
        Sua conta pode não ter acesso a ela, ou houve uma falha momentânea.
      </p>
      <div className="mt-6 flex flex-wrap justify-center gap-3">
        <BotaoSecundario onClick={retry}>Tentar de novo</BotaoSecundario>
        {/* Navegação inteira de propósito: o roteador manteria o erro e os dados em memória. */}
        {/* eslint-disable-next-line @next/next/no-location-assign-relative-destination */}
        <button type="button" onClick={() => window.location.assign("/")} className={classeBotaoPrimario}>
          Ir para o início
        </button>
      </div>
    </div>
  );
}
