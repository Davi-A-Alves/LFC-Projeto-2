import { useState } from 'react'
import { glcParaAp, mensagemDeErro } from '../api'
import { EXEMPLOS_GLC } from '../exemplos'
import type { RespostaGlcParaAp } from '../tipos'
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
      <h2>GLC → Autômato de Pilha</h2>
      <div className="exemplos">
        <span className="rotulo">Exemplos:</span>
        {EXEMPLOS_GLC.map((ex) => (
          <button key={ex.nome} className="secundario" onClick={() => setGramatica(ex.texto)}>
            {ex.nome}
          </button>
        ))}
      </div>
      <label htmlFor="glc-gramatica">Gramática</label>
      <textarea id="glc-gramatica" rows={5} value={gramatica} onChange={(e) => setGramatica(e.target.value)} />
      <label htmlFor="glc-cadeia">Cadeia</label>
      <input id="glc-cadeia" value={cadeia} onChange={(e) => setCadeia(e.target.value)} />
      <button onClick={converter} disabled={carregando}>
        {carregando ? 'Convertendo...' : 'Converter & simular'}
      </button>
      <Erro mensagem={erro} />
      {resposta && (
        <VisualizadorAP key={contador} svg={resposta.svg} simulacao={resposta.simulacao} cadeia={cadeiaSimulada} />
      )}
    </div>
  )
}
