import { useState } from 'react'
import { gerar, mensagemDeErro } from '../api'
import { EXEMPLOS_GLC } from '../exemplos'
import type { ModoGeracao, RespostaGerar } from '../tipos'
import Erro from './Erro'

const mostrar = (forma: string) => (forma === '' ? 'ε' : forma)

export default function AbaGerador() {
  const [gramatica, setGramatica] = useState(EXEMPLOS_GLC[0].texto)
  const [modo, setModo] = useState<ModoGeracao>('sistematico')
  const [quantidade, setQuantidade] = useState(10)
  const [maxTamanho, setMaxTamanho] = useState(8)
  const [resposta, setResposta] = useState<RespostaGerar | null>(null)
  const [escolhida, setEscolhida] = useState<number | null>(null)
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(false)

  async function executar() {
    setErro('')
    setCarregando(true)
    try {
      setResposta(await gerar(gramatica, modo, quantidade, maxTamanho))
      setEscolhida(null)
    } catch (e) {
      setErro(mensagemDeErro(e))
    } finally {
      setCarregando(false)
    }
  }

  const derivacao = resposta && escolhida !== null ? resposta.derivacoes[escolhida] : undefined

  return (
    <div>
      <h2>Gerador de cadeias</h2>
      <div className="exemplos">
        <span className="rotulo">Exemplos:</span>
        {EXEMPLOS_GLC.map((ex) => (
          <button key={ex.nome} className="secundario" onClick={() => setGramatica(ex.texto)}>
            {ex.nome}
          </button>
        ))}
      </div>
      <label htmlFor="ger-gramatica">Gramática</label>
      <textarea id="ger-gramatica" rows={5} value={gramatica} onChange={(e) => setGramatica(e.target.value)} />
      <div className="linha">
        <div>
          <label htmlFor="ger-modo">Modo</label>
          <select id="ger-modo" value={modo} onChange={(e) => setModo(e.target.value as ModoGeracao)}>
            <option value="sistematico">Sistemático</option>
            <option value="aleatorio">Aleatório</option>
          </select>
        </div>
        <div>
          <label htmlFor="ger-qtd">Quantidade</label>
          <input id="ger-qtd" type="number" min={1} value={quantidade} onChange={(e) => setQuantidade(Number(e.target.value))} />
        </div>
        <div>
          <label htmlFor="ger-max">Tamanho máximo</label>
          <input id="ger-max" type="number" min={1} value={maxTamanho} onChange={(e) => setMaxTamanho(Number(e.target.value))} />
        </div>
      </div>
      <button onClick={executar} disabled={carregando}>
        {carregando ? 'Gerando...' : 'Gerar'}
      </button>
      <Erro mensagem={erro} />
      {resposta && (
        <section>
          <h3>Cadeias ({resposta.cadeias.length})</h3>
          <ul className="lista-cadeias">
            {resposta.cadeias.map((c, i) => (
              <li key={i}>
                <button
                  className={i === escolhida ? 'secundario ativo' : 'secundario'}
                  aria-pressed={i === escolhida}
                  onClick={() => setEscolhida(i)}
                >
                  {mostrar(c)}
                </button>
              </li>
            ))}
          </ul>
          {derivacao && (
            <div>
              <h3>Derivação</h3>
              <pre className="bloco">{derivacao.map(mostrar).join(' ⇒ ')}</pre>
            </div>
          )}
        </section>
      )}
    </div>
  )
}
