import { useState } from 'react'
import { glcParaAp, mensagemDeErro } from '../api'
import { EXEMPLOS_GLC } from '../exemplos'
import type { RespostaGlcParaAp } from '../tipos'
import Conceitos from './Conceitos'
import Erro from './Erro'
import VisualizadorAP from './VisualizadorAP'

export default function AbaGlcParaAp() {
  const [gramatica, setGramatica] = useState(EXEMPLOS_GLC[0].texto)
  const [cadeia, setCadeia] = useState('aabb')
  const [resposta, setResposta] = useState<RespostaGlcParaAp | null>(null)
  const [cadeiaSimulada, setCadeiaSimulada] = useState('')
  const [contador, setContador] = useState(0) // muda a cada simulação: reinicia a animação
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(false)

  async function converter() {
    setErro('')
    setCarregando(true)
    try {
      setResposta(await glcParaAp(gramatica, cadeia))
      setCadeiaSimulada(cadeia)
      setContador((n) => n + 1)
    } catch (e) {
      setErro(mensagemDeErro(e))
    } finally {
      setCarregando(false)
    }
  }

  return (
    <div>
      <div className="area">
        <div className="card painel">
          <h2>1. Defina a gramática</h2>
          <p className="intro">Uma regra por linha. A primeira cabeça é o símbolo inicial.</p>
          <div className="exemplos">
            <span className="rotulo">Exemplos:</span>
            {EXEMPLOS_GLC.map((ex) => (
              <button key={ex.nome} className="secundario" onClick={() => setGramatica(ex.texto)}>
                {ex.nome}
              </button>
            ))}
          </div>
          <label htmlFor="glc-gramatica">Gramática</label>
          <textarea id="glc-gramatica" rows={5} spellCheck={false} value={gramatica} onChange={(e) => setGramatica(e.target.value)} />
          <label htmlFor="glc-cadeia">Cadeia</label>
          <input id="glc-cadeia" value={cadeia} onChange={(e) => setCadeia(e.target.value)} />
          <div className="acoes">
            <button className="primario" onClick={converter} disabled={carregando}>
              {carregando ? 'Convertendo...' : 'Converter e simular'}
            </button>
          </div>
          <p className="dica">
            <strong>Notação:</strong> use <code>→</code> ou <code>-&gt;</code> para a seta, <code>|</code> para alternativas,
            letra maiúscula para não terminal e <code>ε</code> (ou <code>λ</code>, <code>&amp;</code>) para a palavra vazia.
          </p>
          <Erro mensagem={erro} />
        </div>
        <div className="card painel">
          <h2>2. Autômato e simulação</h2>
          {resposta ? (
            <VisualizadorAP key={contador} svg={resposta.svg} simulacao={resposta.simulacao} cadeia={cadeiaSimulada} />
          ) : (
            <div className="vazio">
              <div>
                <span className="brilho">✳</span>O autômato gerado aparece aqui.
              </div>
            </div>
          )}
        </div>
      </div>
      <Conceitos
        itens={[
          { titulo: 'q_inicio', texto: 'Empilha $ e o símbolo inicial da gramática, depois vai para q_laco.' },
          { titulo: 'q_laco', texto: 'Se o topo é variável, troca por uma regra. Se é terminal, lê e desempilha.' },
          { titulo: 'q_aceita', texto: 'Quando o $ chega ao topo, a cadeia foi toda lida e o autômato aceita.' },
        ]}
      />
    </div>
  )
}
