import { useState } from 'react'
import { mensagemDeErro, simular } from '../api'
import { AP_EXEMPLO_JSON } from '../exemplos'
import type { RespostaSimular } from '../tipos'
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
      <h2>Simulador de AP</h2>
      <label htmlFor="sim-json">Autômato de pilha (JSON)</label>
      <textarea id="sim-json" rows={14} value={json} onChange={(e) => setJson(e.target.value)} />
      <label htmlFor="sim-cadeia">Cadeia</label>
      <input id="sim-cadeia" value={cadeia} onChange={(e) => setCadeia(e.target.value)} />
      <button onClick={executar} disabled={carregando}>
        {carregando ? 'Simulando...' : 'Simular'}
      </button>
      <Erro mensagem={erro} />
      {resposta && (
        <VisualizadorAP key={contador} svg={resposta.svg} simulacao={resposta.simulacao} cadeia={cadeiaSimulada} />
      )}
    </div>
  )
}
