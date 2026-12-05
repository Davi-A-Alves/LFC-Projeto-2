import { useEffect, useRef, useState } from 'react'
import type { Simulacao } from '../tipos'
import Pilha from './Pilha'

type Props = { svg: string; simulacao: Simulacao; cadeia: string }

// Pinta só o nó do estado atual no SVG do Graphviz.
function pintarEstado(raiz: HTMLElement, estado: string) {
  raiz.querySelectorAll<SVGGElement>('g.node').forEach((no) => {
    const nome = no.querySelector('title')?.textContent?.trim()
    const ativo = nome === estado
    no.querySelectorAll<SVGElement>('ellipse, polygon').forEach((forma) => {
      forma.style.fill = ativo ? '#f5c542' : ''
    })
  })
}

export default function VisualizadorAP({ svg, simulacao, cadeia }: Props) {
  const { passos } = simulacao
  const [indice, setIndice] = useState(0)
  const [tocando, setTocando] = useState(true)
  const caixaSvg = useRef<HTMLDivElement>(null)

  // 1 passo por segundo.
  useEffect(() => {
    if (!tocando || indice >= passos.length - 1) return
    const id = setTimeout(() => setIndice((i) => i + 1), 1000)
    return () => clearTimeout(id)
  }, [tocando, indice, passos.length])

  const passo = passos[Math.min(indice, passos.length - 1)]

  useEffect(() => {
    if (caixaSvg.current && passo) pintarEstado(caixaSvg.current, passo.estado)
  }, [passo, svg])

  if (!passo) return null

  const consumidos = cadeia.length - passo.restante.length
  const fim = indice >= passos.length - 1

  function tocarOuPausar() {
    if (fim) {
      setIndice(0)
      setTocando(true)
    } else {
      setTocando(!tocando)
    }
  }

  function ir(novo: number) {
    setTocando(false)
    setIndice(Math.max(0, Math.min(passos.length - 1, novo)))
  }

  return (
    <section className="visualizador">
      {/* O SVG vem da nossa API local (Graphviz), gerado a partir de dados nossos. */}
      <div
        className="caixa-svg"
        ref={caixaSvg}
        dangerouslySetInnerHTML={{ __html: svg }}
      />

      <div className="controles">
        <button onClick={() => ir(indice - 1)} disabled={indice === 0}>
          Anterior
        </button>
        <button onClick={tocarOuPausar}>{tocando && !fim ? 'Pausar' : 'Play'}</button>
        <button onClick={() => ir(indice + 1)} disabled={fim}>
          Próximo
        </button>
        <span className="contador">
          Passo {indice + 1} / {passos.length}
        </span>
      </div>

      <div className="estado-simulacao">
        <div>
          <span className="rotulo">Cadeia</span>
          <p className="cadeia" aria-label={`Cadeia: ${cadeia || 'vazia'}`}>
            {cadeia === '' && <span className="pilha-vazia">ε</span>}
            {cadeia.split('').map((c, i) => (
              <span
                key={i}
                className={i === consumidos ? 'letra atual' : i < consumidos ? 'letra lida' : 'letra'}
              >
                {c}
              </span>
            ))}
          </p>
          <span className="rotulo">Estado: {passo.estado}</span>
          <p className="transicao">{passo.transicao ?? 'Configuração inicial'}</p>
        </div>
        <Pilha pilha={passo.pilha} />
      </div>

      {fim && (
        <p className={simulacao.aceito ? 'resultado aceita' : 'resultado rejeita'} role="status">
          {simulacao.aceito ? 'ACEITA' : 'REJEITA'}
          <small>configurações exploradas: {simulacao.configuracoes_exploradas}</small>
        </p>
      )}
    </section>
  )
}
