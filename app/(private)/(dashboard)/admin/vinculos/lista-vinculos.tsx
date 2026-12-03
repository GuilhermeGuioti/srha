"use client";

import { useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import { LinkTexto } from "../../../../../components/LinkTexto";
import { BotaoPrimario } from "../../../../../components/BotaoPrimario";
import { BotaoSecundario } from "../../../../../components/BotaoSecundario";
import { ModalRenovacao } from "../../../../../components/ModalRenovacao";
import type { TipoVinculo } from "../../../../../components/CamposVinculo";
import { NomeCurso } from "../../../../../components/NomeCurso";
import { Destaque } from "../../../../../components/Destaque";
import { SeletorFiltro } from "../../../../../components/SeletorFiltro";
import { Tabela } from "../../../../../components/Tabela";
import { CabecalhoAdmin } from "../../../../../components/CabecalhoAdmin";
import { CampoBusca } from "../../../../../components/CampoBusca";
import { AcaoTabela } from "../../../../../components/AcaoTabela";
import { IconeRemover } from "../../../../../components/Icones";
import { ImportadorPlanilha } from "../../../../../components/ImportadorPlanilha";
import { MODELOS_IMPORTACAO } from "../../../../../lib/importacao";
import { useBusca } from "../../../../../lib/hooks/useBusca";
import { useFiltros } from "../../../../../lib/hooks/useFiltros";
import { contem, opcoesUnicas } from "../../../../../lib/filtro";
import { LimparFiltros } from "../../../../../components/LimparFiltros";
import {
  acaoPreviaRenovacao,
  acaoRenovarVinculos,
  acaoDesvincularDocente,
  acaoDesvincularCoordenador,
  acaoImportarVinculosDocente,
  acaoImportarVinculosCoordenador,
} from "./acoes";
import { ModalVinculo } from "./modal-vinculo";

type Periodo = { id: number; rotulo: string; encerrado: boolean };
type Curso = { id: number; codigo: string; nome: string };
type Opcao = { id: number; nome: string };
type VinculoDocente = {
  id: number;
  periodoLetivoId: number;
  periodoRotulo: string;
  encerrado: boolean;
  cursoId: number;
  cursoCodigo: string;
  cursoNome: string;
  docenteId: number;
  docenteNome: string;
};
type VinculoCoordenador = {
  id: number;
  cursoId: number;
  cursoCodigo: string;
  cursoNome: string;
  coordenadorId: number;
  coordenadorNome: string;
};

export function ListaVinculos({
  periodos,
  vinculosDocente,
  vinculosCoordenador,
  cursos,
  usuarios,
}: {
  periodos: Periodo[];
  vinculosDocente: VinculoDocente[];
  vinculosCoordenador: VinculoCoordenador[];
  cursos: Curso[];
  usuarios: Opcao[];
}) {
  const router = useRouter();
  // Os modais são montados só abertos, para o formulário abrir zerado.
  const [modo, setModo] = useState<TipoVinculo | null>(null);
  const [renovando, setRenovando] = useState(false);
  const [, startTransition] = useTransition();
  const buscaDocentes = useBusca();
  const buscaCoordenadores = useBusca();
  const filtrosDocentes = useFiltros("curso", "pessoa", "periodo");
  const filtrosCoordenadores = useFiltros("curso", "pessoa");
  // Período encerrado não ganha nem perde docente: fica só no filtro, para consulta.
  const periodosAbertos = periodos.filter((periodo) => !periodo.encerrado);

  const docentesFiltrados = vinculosDocente.filter(
    ({ cursoId, cursoNome, cursoCodigo, docenteId, docenteNome, periodoLetivoId }) => {
      const { curso, pessoa, periodo } = filtrosDocentes.valores;
      return (
        (!curso || cursoId === Number(curso)) &&
        (!pessoa || docenteId === Number(pessoa)) &&
        (!periodo || periodoLetivoId === Number(periodo)) &&
        contem(buscaDocentes.normalizado, docenteNome, cursoNome, cursoCodigo)
      );
    },
  );
  const coordenadoresFiltrados = vinculosCoordenador.filter(
    ({ cursoId, cursoNome, cursoCodigo, coordenadorId, coordenadorNome }) => {
      const { curso, pessoa } = filtrosCoordenadores.valores;
      return (
        (!curso || cursoId === Number(curso)) &&
        (!pessoa || coordenadorId === Number(pessoa)) &&
        contem(buscaCoordenadores.normalizado, coordenadorNome, cursoNome, cursoCodigo)
      );
    },
  );
  const filtrandoDocentes = buscaDocentes.normalizado !== "" || filtrosDocentes.ativos;
  const filtrandoCoordenadores = buscaCoordenadores.normalizado !== "" || filtrosCoordenadores.ativos;

  function abrirNovo(novoModo: TipoVinculo) {
    setModo(novoModo);
  }

  function remover(tipoVinculo: TipoVinculo, id: number, rotulo: string) {
    if (!window.confirm(`Remover o vínculo de ${rotulo}?`)) return;
    startTransition(async () => {
      const resultado = await (tipoVinculo === "docente" ? acaoDesvincularDocente(id) : acaoDesvincularCoordenador(id));
      if (!resultado.ok) {
        // Fora do modal não há onde pendurar MensagemErro — mesmo canal nativo
        // do confirm acima.
        window.alert(resultado.erro);
        return;
      }
      router.refresh();
    });
  }

  return (
    <div className="flex flex-col gap-8">
      <CabecalhoAdmin
        titulo="Vínculos"
        subtitulo={
          <p className="text-[15px] text-tinta-suave">
            Quem dá aula em qual curso, por período, e quem coordena cada curso. Período encerrado já foi: os
            docentes dele não mudam mais.
          </p>
        }
      />

      {periodos.length === 0 && (
        <Destaque como="p" tom="aguardando" className="text-[15px] text-tinta">
          Nenhum período letivo cadastrado.{" "}
          <LinkTexto href="/admin/periodos">Cadastre um período</LinkTexto>{" "}
          antes de vincular docentes a cursos.
        </Destaque>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2 lg:items-start">
        {periodos.length > 0 && (
          <section className="flex flex-col gap-4">
            <CabecalhoAdmin
              nivel={2}
              titulo="Docentes por curso"
              acao={
                <>
                  {periodosAbertos.length > 0 && (
                    <BotaoSecundario onClick={() => setRenovando(true)}>Renovar do período anterior</BotaoSecundario>
                  )}
                  <ImportadorPlanilha
                    modelo={MODELOS_IMPORTACAO.vinculosDocente}
                    eyebrow="ADMINISTRAÇÃO · VÍNCULOS"
                    titulo="Importar vínculos de docentes"
                    descricao="Um vínculo por linha, com o curso pelo código. Docente e curso precisam estar cadastrados e ativos, e o período, cadastrado e não encerrado; vínculo que já existe é ignorado."
                    complementoAcessivel="de vínculos de docentes"
                    acao={acaoImportarVinculosDocente}
                  />
                  <BotaoPrimario onClick={() => abrirNovo("docente")} icone>
                    Vincular docente
                  </BotaoPrimario>
                </>
              }
            />

            <div className="flex flex-wrap gap-2">
              <CampoBusca
                id="busca-docentes"
                rotuloAcessivel="Buscar por nome do docente, nome ou código do curso"
                placeholder="Buscar por docente ou curso…"
                valor={buscaDocentes.valor}
                onChange={buscaDocentes.definir}
              />
              <SeletorFiltro
                id="filtro-curso-docentes"
                rotuloAcessivel="Filtrar docentes por curso"
                valor={filtrosDocentes.valores.curso}
                onChange={filtrosDocentes.definir("curso")}
                todos="Todos os cursos"
                opcoes={opcoesUnicas(vinculosDocente, (v) => ({ valor: v.cursoId, rotulo: v.cursoNome }))}
              />
              <SeletorFiltro
                id="filtro-pessoa-docentes"
                rotuloAcessivel="Filtrar por docente"
                valor={filtrosDocentes.valores.pessoa}
                onChange={filtrosDocentes.definir("pessoa")}
                todos="Todos os docentes"
                opcoes={opcoesUnicas(vinculosDocente, (v) => ({ valor: v.docenteId, rotulo: v.docenteNome }))}
              />
              <SeletorFiltro
                id="filtro-periodo-docentes"
                rotuloAcessivel="Filtrar por período letivo"
                valor={filtrosDocentes.valores.periodo}
                onChange={filtrosDocentes.definir("periodo")}
                todos="Todos os períodos"
                opcoes={periodos.map((periodo) => ({ valor: periodo.id, rotulo: periodo.rotulo }))}
              />
              <LimparFiltros
                ativo={filtrandoDocentes}
                onLimpar={() => { filtrosDocentes.limpar(); buscaDocentes.definir(""); }}
              />
            </div>

            <Tabela<VinculoDocente>
              minWidthPx={0}
              linhas={docentesFiltrados}
              chave={(vinculo) => vinculo.id}
              vazio={
                filtrandoDocentes
                  ? "Nenhum vínculo encontrado."
                  : "Nenhum docente vinculado."
              }
              colunas={[
                {
                  cabecalho: "Curso",
                  largura: "38%",
                  render: (vinculo) => <NomeCurso codigo={vinculo.cursoCodigo} nome={vinculo.cursoNome} />,
                },
                { cabecalho: "Docente", largura: "38%", render: (vinculo) => vinculo.docenteNome },
                {
                  cabecalho: "Período",
                  largura: "12%",
                  classeCelula: "font-mono text-[13px] tabular-nums text-tinta-suave",
                  render: (vinculo) => vinculo.periodoRotulo,
                },
                {
                  cabecalho: "",
                  alinhado: "direita",
                  largura: "12%",
                  render: (vinculo) =>
                    vinculo.encerrado ? null : (
                      <AcaoTabela
                        cor="devolvido"
                        rotulo={`Remover vínculo de ${vinculo.docenteNome} em ${vinculo.cursoNome}`}
                        onClick={() => remover("docente", vinculo.id, `${vinculo.docenteNome} em ${vinculo.cursoNome}`)}
                      >
                        <IconeRemover className="h-[18px] w-[18px]" />
                      </AcaoTabela>
                    ),
                },
              ]}
            />
          </section>
        )}

        <section className="flex flex-col gap-4">
          <CabecalhoAdmin
            nivel={2}
            titulo="Coordenadores por curso"
            acao={
              <>
                <ImportadorPlanilha
                  modelo={MODELOS_IMPORTACAO.vinculosCoordenador}
                  eyebrow="ADMINISTRAÇÃO · VÍNCULOS"
                  titulo="Importar vínculos de coordenadores"
                  descricao="Um vínculo por linha, com o curso pelo código. O primeiro coordenador ativo cadastrado para o curso recebe os relatórios para avaliação — as linhas são gravadas na ordem da planilha. Vínculo que já existe é ignorado."
                  complementoAcessivel="de vínculos de coordenadores"
                  acao={acaoImportarVinculosCoordenador}
                />
                <BotaoPrimario onClick={() => abrirNovo("coordenador")} icone>
                  Vincular coordenador
                </BotaoPrimario>
              </>
            }
          />

          <div className="flex flex-wrap gap-2">
            <CampoBusca
              id="busca-coordenadores"
              rotuloAcessivel="Buscar por nome do coordenador, nome ou código do curso"
              placeholder="Buscar por coordenador ou curso…"
              valor={buscaCoordenadores.valor}
              onChange={buscaCoordenadores.definir}
            />
            <SeletorFiltro
              id="filtro-curso-coordenadores"
              rotuloAcessivel="Filtrar coordenadores por curso"
              valor={filtrosCoordenadores.valores.curso}
              onChange={filtrosCoordenadores.definir("curso")}
              todos="Todos os cursos"
              opcoes={opcoesUnicas(vinculosCoordenador, (v) => ({ valor: v.cursoId, rotulo: v.cursoNome }))}
            />
            <SeletorFiltro
              id="filtro-pessoa-coordenadores"
              rotuloAcessivel="Filtrar por coordenador"
              valor={filtrosCoordenadores.valores.pessoa}
              onChange={filtrosCoordenadores.definir("pessoa")}
              todos="Todos os coordenadores"
              opcoes={opcoesUnicas(vinculosCoordenador, (v) => ({ valor: v.coordenadorId, rotulo: v.coordenadorNome }))}
            />
            <LimparFiltros
              ativo={filtrandoCoordenadores}
              onLimpar={() => { filtrosCoordenadores.limpar(); buscaCoordenadores.definir(""); }}
            />
          </div>

          <Tabela<VinculoCoordenador>
            minWidthPx={0}
            linhas={coordenadoresFiltrados}
            chave={(vinculo) => vinculo.id}
            vazio={
              filtrandoCoordenadores ? "Nenhum vínculo encontrado." : "Nenhum coordenador vinculado."
            }
            colunas={[
              {
                cabecalho: "Curso",
                largura: "38%",
                render: (vinculo) => <NomeCurso codigo={vinculo.cursoCodigo} nome={vinculo.cursoNome} />,
              },
              { cabecalho: "Coordenador", largura: "38%", render: (vinculo) => vinculo.coordenadorNome },
              {
                cabecalho: "",
                alinhado: "direita",
                largura: "24%",
                render: (vinculo) => (
                  <AcaoTabela
                    cor="devolvido"
                    rotulo={`Remover vínculo de ${vinculo.coordenadorNome} em ${vinculo.cursoNome}`}
                    onClick={() =>
                      remover("coordenador", vinculo.id, `${vinculo.coordenadorNome} em ${vinculo.cursoNome}`)
                    }
                  >
                    <IconeRemover className="h-[18px] w-[18px]" />
                  </AcaoTabela>
                ),
              },
            ]}
          />
        </section>
      </div>

      {modo && (
        <ModalVinculo
          tipo={modo}
          onFechar={() => setModo(null)}
          cursos={cursos}
          periodos={periodosAbertos}
          pessoas={usuarios.map((usuario) => ({ id: usuario.id, rotulo: usuario.nome }))}
        />
      )}

      {renovando && periodosAbertos.length > 0 && (
        <ModalRenovacao
          eyebrow="ADMINISTRAÇÃO · VÍNCULOS"
          onFechar={() => setRenovando(false)}
          periodoId={periodosAbertos[0].id}
          periodos={periodosAbertos}
          carregarPrevia={acaoPreviaRenovacao}
          renovar={acaoRenovarVinculos}
        />
      )}
    </div>
  );
}
