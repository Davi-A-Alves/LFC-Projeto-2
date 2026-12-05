import { useState } from 'react'
import { mensagemDeErro, simular } from '../api'
import { AP_EXEMPLO_JSON } from '../exemplos'
import type { RespostaSimular } from '../tipos'
import Conceitos from './Conceitos'
import Erro from './Erro'
import VisualizadorAP from './VisualizadorAP'

export default function AbaSimulador() {
  const [json, setJson] = useState(AP_EXEMPLO_JSON)
  const [cadeia, setCadeia] = useState('aabb')
  const [resposta, setResposta] = useState<RespostaSimular | null>(null)
  const [cadeiaSimulada, setCadeiaSimulada] = useState('')
  const [contador, setContador] = useState(0) // muda a cada simulação: reinicia a animação
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(false)

  async function executar() {
    setErro('')
    let ap
    try {
      ap = JSON.parse(json)
    } catch {
      setErro('JSON inválido: confira vírgulas e aspas.')
      return
    }
    setCarregando(true)
    try {
      setResposta(await simular(ap, cadeia))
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
          <h2>1. Autômato e cadeia</h2>
          <p className="intro">O autômato pode ser não determinístico; a busca testa todos os caminhos.</p>
          <label htmlFor="sim-json">Autômato de pilha (JSON)</label>
          <textarea id="sim-json" rows={14} spellCheck={false} value={json} onChange={(e) => setJson(e.target.value)} />
          <label htmlFor="sim-cadeia">Cadeia</label>
          <input id="sim-cadeia" value={cadeia} onChange={(e) => setCadeia(e.target.value)} />
          <div className="acoes">
            <button className="primario" onClick={executar} disabled={carregando}>
              {carregando ? 'Simulando...' : 'Simular'}
            </button>
          </div>
          <Erro mensagem={erro} />
        </div>
        <div className="card painel">
          <h2>2. Simulação</h2>
          {resposta ? (
            <VisualizadorAP key={contador} svg={resposta.svg} simulacao={resposta.simulacao} cadeia={cadeiaSimulada} />
          ) : (
            <div className="vazio">
              <div>
                <span className="brilho">✳</span>O desenho e a simulação aparecem aqui.
              </div>
            </div>
          )}
        </div>
      </div>
      <Conceitos
        itens={[
          { titulo: 'Configuração', texto: 'Estado atual, parte da cadeia que falta ler e conteúdo da pilha.' },
          { titulo: 'Não determinismo', texto: 'Várias transições podem valer ao mesmo tempo. A busca em largura explora todas.' },
          { titulo: 'Aceitação', texto: 'A cadeia é aceita se algum caminho termina em estado final com toda a cadeia lida.' },
        ]}
      />
    </div>
  )
}
