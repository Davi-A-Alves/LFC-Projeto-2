import { useState } from 'react'
import { apParaGlc, mensagemDeErro } from '../api'
import { AP_EXEMPLO_JSON } from '../exemplos'
import type { RespostaApParaGlc } from '../tipos'
import Conceitos from './Conceitos'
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
      <div className="area">
        <div className="card painel">
          <h2>1. Descreva o autômato</h2>
          <p className="intro">JSON com estados, alfabetos, estado inicial, finais e transições.</p>
          <label htmlFor="ap-json">Autômato de pilha (JSON)</label>
          <textarea id="ap-json" rows={14} spellCheck={false} value={json} onChange={(e) => setJson(e.target.value)} />
          <div className="acoes">
            <button className="primario" onClick={converter} disabled={carregando}>
              {carregando ? 'Convertendo...' : 'Converter'}
            </button>
          </div>
          <Erro mensagem={erro} />
        </div>
        <div className="card painel">
          <h2>2. Gramática equivalente</h2>
          {resposta ? (
            <section>
              <p className="intro">
                {resposta.num_regras} regras · variável inicial: <strong>{resposta.variavel_inicial}</strong>
              </p>
              <pre className="bloco">{resposta.gramatica}</pre>
            </section>
          ) : (
            <div className="vazio">
              <div>
                <span className="brilho">✳</span>A gramática gerada aparece aqui.
              </div>
            </div>
          )}
        </div>
      </div>
      <Conceitos
        itens={[
          { titulo: 'Variável A_pq', texto: 'Gera as cadeias que levam o autômato de p a q, com a pilha igual no início e no fim.' },
          { titulo: 'Variável inicial', texto: 'Vai do estado inicial ao estado de aceitação, com a pilha vazia.' },
          { titulo: 'Regras', texto: 'Cada transição e cada estado intermediário viram regras que dividem o caminho em partes.' },
        ]}
      />
    </div>
  )
}
