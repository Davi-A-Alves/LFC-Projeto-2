import { useState } from 'react'
import { gerar, mensagemDeErro } from '../api'
import { EXEMPLOS_GLC } from '../exemplos'
import type { ModoGeracao, RespostaGerar } from '../tipos'
import Conceitos from './Conceitos'
import Erro from './Erro'

const mostrar = (forma: string) => (forma === '' ? 'ε' : forma)
const ehNaoTerminal = (simbolo: string) => /^\p{Lu}$/u.test(simbolo)

// Cada símbolo vira um <span>; os não terminais (maiúsculas) ganham destaque.
function FormaSentencial({ forma }: { forma: string }) {
  if (forma === '' || forma === 'ε') return <>ε</>
  return (
    <>
      {Array.from(forma).map((s, i) => (
        <span key={i} className={ehNaoTerminal(s) ? 'nt' : undefined}>
          {s}
        </span>
      ))}
    </>
  )
}

export default function AbaGerador() {
  const [gramatica, setGramatica] = useState(EXEMPLOS_GLC[0].texto)
  const [modo, setModo] = useState<ModoGeracao>('sistematico')
  const [quantidade, setQuantidade] = useState(10)
  const [maxTamanho, setMaxTamanho] = useState(8)
  const [resposta, setResposta] = useState<RespostaGerar | null>(null)
  const [escolhida, setEscolhida] = useState<number | null>(null)
  const [erro, setErro] = useState('')
  const [aviso, setAviso] = useState('')
  const [carregando, setCarregando] = useState(false)

  async function executar() {
    setErro('')
    setAviso('')
    setCarregando(true)
    try {
      const r = await gerar(gramatica, modo, quantidade, maxTamanho)
      setResposta(r)
      setEscolhida(r.cadeias.length > 0 ? 0 : null)
      if (r.cadeias.length === 0) {
        setAviso('Nenhuma cadeia encontrada. Tente aumentar o tamanho máximo ou gerar de novo.')
      } else if (r.interrompidas) {
        setAviso(
          `${r.interrompidas} tentativa(s) passaram do limite de passos e foram encerradas à força. ` +
            'Aumente o limite ou tente de novo: uma gramática recursiva pode levar vários passos até terminar.',
        )
      }
    } catch (e) {
      setErro(mensagemDeErro(e))
    } finally {
      setCarregando(false)
    }
  }

  function limpar() {
    setResposta(null)
    setEscolhida(null)
    setErro('')
    setAviso('')
  }

  const temCadeias = resposta !== null && resposta.cadeias.length > 0
  const derivacao = temCadeias && escolhida !== null ? resposta.derivacoes[escolhida] : undefined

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
          <label htmlFor="ger-gramatica">Regras de produção</label>
          <textarea id="ger-gramatica" rows={5} spellCheck={false} value={gramatica} onChange={(e) => setGramatica(e.target.value)} />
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
          <div className="acoes">
            <button className="primario" onClick={executar} disabled={carregando}>
              {carregando ? 'Gerando...' : 'Gerar cadeias'}
            </button>
            <button className="secundario" onClick={limpar}>
              Limpar resultados
            </button>
          </div>
          <p className="dica">
            <strong>Notação:</strong> use <code>→</code> ou <code>-&gt;</code> para a seta, <code>|</code> para alternativas,
            letra maiúscula para não terminal e <code>ε</code> (ou <code>λ</code>, <code>&amp;</code>) para a palavra vazia.
          </p>
          <Erro mensagem={erro} />
          {aviso && (
            <div className="info" role="status">
              {aviso}
            </div>
          )}
        </div>

        <div className="card painel" aria-live="polite">
          <div className="cabeca-resultado">
            <h2>2. Explore as derivações</h2>
            <span className="contagem">
              {temCadeias ? `${resposta.cadeias.length} ${resposta.cadeias.length === 1 ? 'cadeia' : 'cadeias'}` : ''}
            </span>
          </div>
          {!temCadeias && (
            <div className="vazio">
              <div>
                <span className="brilho">✳</span>As cadeias geradas aparecem aqui.
                <br />
                Selecione uma para ver sua derivação.
              </div>
            </div>
          )}
          {temCadeias && (
            <ul className="lista-cadeias">
              {resposta.cadeias.map((c, i) => {
                const passos = resposta.derivacoes[i].length - 1
                return (
                  <li key={i}>
                    <button
                      className={i === escolhida ? 'cadeia-item selecionada' : 'cadeia-item'}
                      aria-pressed={i === escolhida}
                      onClick={() => setEscolhida(i)}
                    >
                      <span className="valor">{mostrar(c)}</span>
                      <span className="etiqueta">
                        {passos} {passos === 1 ? 'passo' : 'passos'}
                      </span>
                    </button>
                  </li>
                )
              })}
            </ul>
          )}
          {derivacao && escolhida !== null && (
            <div className="derivacao">
              <h3>Derivação da cadeia {escolhida + 1}</h3>
              <p>Cada linha aplica uma produção ao não terminal azul.</p>
              <div className="passos">
                {derivacao.map((forma, i) => (
                  <div className="passo" key={i}>
                    <span className="passo-num">{i}</span>
                    <span className="passo-texto">
                      <FormaSentencial forma={forma} />
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
      <Conceitos
        itens={[
          { titulo: 'Não terminais', texto: 'Símbolos que ainda podem ser trocados por uma produção.' },
          { titulo: 'Derivação', texto: 'Sequência de trocas que começa no símbolo inicial e termina na cadeia.' },
          { titulo: 'Limite de passos', texto: 'Corta uma tentativa longa. Gramáticas recursivas podem não terminar.' },
        ]}
      />
    </div>
  )
}
