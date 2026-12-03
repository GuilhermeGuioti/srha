"use client";

import { useEffect, useRef, useState } from "react";
import { acaoContaAtual } from "../lib/auth/acoes";
import { classeBotaoPrimario } from "./BotaoPrimario";

// Sair (ou entrar com outra conta) numa aba não avisa as outras. Ao voltar para
// esta, confere quem está logado e bloqueia a tela antes de qualquer clique dar
// erro. É só conforto: quem barra de verdade são os guards no servidor.
export function VigiaSessao({ usuarioId }: { usuarioId: number }) {
  // undefined: a sessão desta tela continua valendo.
  const [outraConta, setOutraConta] = useState<number | null | undefined>(undefined);
  const ref = useRef<HTMLDialogElement>(null);
  const bloqueada = outraConta !== undefined;

  useEffect(() => {
    async function conferir() {
      if (document.visibilityState !== "visible") return;
      try {
        const atual = await acaoContaAtual();
        // A mesma conta de volta libera a tela, sem perder o que estava digitado.
        setOutraConta(atual === usuarioId ? undefined : atual);
      } catch {
        // Sem rede não dá para saber; a próxima volta à aba confere de novo.
      }
    }
    window.addEventListener("focus", conferir);
    document.addEventListener("visibilitychange", conferir);
    return () => {
      window.removeEventListener("focus", conferir);
      document.removeEventListener("visibilitychange", conferir);
    };
  }, [usuarioId]);

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (bloqueada && !dialog.open) dialog.showModal();
    if (!bloqueada && dialog.open) dialog.close();
  }, [bloqueada]);

  const trocou = typeof outraConta === "number";

  return (
    // Sem botão de fechar e sem Esc: não há o que fazer nesta tela sem sessão.
    <dialog
      ref={ref}
      aria-labelledby="vigia-sessao-titulo"
      onCancel={(evento) => evento.preventDefault()}
      // O navegador fecha no segundo Esc mesmo com o cancel recusado.
      onClose={() => {
        if (bloqueada) ref.current?.showModal();
      }}
      className="m-auto w-[calc(100%-2rem)] max-w-md rounded-3xl border border-borda bg-superficie p-6 text-tinta shadow-flutuante backdrop:bg-[#0b2235]/55 backdrop:backdrop-blur-[2px] open:animate-surgir"
    >
      <h2 id="vigia-sessao-titulo" className="text-[22px] font-extrabold tracking-tight">
        {trocou ? "Outra conta entrou neste navegador" : "Sua sessão foi encerrada"}
      </h2>
      <p className="mt-2 text-[15px] leading-relaxed text-tinta-suave">
        {trocou
          ? "Esta tela é da conta anterior e não pode mais ser usada. Continue com a conta atual."
          : "Você saiu em outra aba, ou o acesso desta conta mudou. Entre de novo para continuar."}{" "}
        O que não foi salvo nesta tela será perdido.
      </p>
      <div className="mt-6 flex justify-end">
        {/* Navegação inteira, não do roteador: descarta tudo o que era da conta anterior. */}
        <button
          type="button"
          onClick={() => window.location.assign(trocou ? "/" : "/login")}
          className={classeBotaoPrimario}
        >
          {trocou ? "Continuar com a conta atual" : "Entrar de novo"}
        </button>
      </div>
    </dialog>
  );
}
