import { useState } from 'react'
import { apParaGlc, mensagemDeErro } from '../api'
import { AP_EXEMPLO_JSON } from '../exemplos'
import type { RespostaApParaGlc } from '../tipos'
import Erro from './Erro'

export default function AbaApParaGlc() {
  const [json, setJson] = useState(AP_EXEMPLO_JSON)
  const [resposta, setResposta] = useState<RespostaApParaGlc | null>(null)
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(false)

  async function converter() {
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
      setResposta(await apParaGlc(ap))
    } catch (e) {
      setErro(mensagemDeErro(e))
    } finally {
      setCarregando(false)
    }
  }

  return (
    <div>
      <h2>Autômato de Pilha → GLC</h2>
      <label htmlFor="ap-json">Autômato de pilha (JSON)</label>
      <textarea id="ap-json" rows={14} value={json} onChange={(e) => setJson(e.target.value)} />
      <button onClick={converter} disabled={carregando}>
        {carregando ? 'Convertendo...' : 'Converter'}
      </button>
      <Erro mensagem={erro} />
      {resposta && (
        <section>
          <p>
            {resposta.num_regras} regras · variável inicial: <strong>{resposta.variavel_inicial}</strong>
          </p>
          <pre className="bloco">{resposta.gramatica}</pre>
        </section>
      )}
    </div>
  )
}
