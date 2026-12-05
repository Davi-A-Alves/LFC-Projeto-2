import { useState } from 'react'
import './App.css'
import AbaApParaGlc from './components/AbaApParaGlc'
import AbaGerador from './components/AbaGerador'
import AbaGlcParaAp from './components/AbaGlcParaAp'
import AbaSimulador from './components/AbaSimulador'

const ABAS = [
  { id: 'glc-ap', nome: 'GLC → AP' },
  { id: 'ap-glc', nome: 'AP → GLC' },
  { id: 'sim', nome: 'Simulador de AP' },
  { id: 'ger', nome: 'Gerador de cadeias' },
]

export default function App() {
  const [aba, setAba] = useState('glc-ap')
  return (
    <>
      <header className="hero-topo">
        <div className="hero">
          <p className="eyebrow">Linguagens Formais e Computabilidade</p>
          <h1>Gramáticas livres de contexto e autômatos de pilha</h1>
          <p>Converta GLC e AP, simule cadeias passo a passo e gere palavras de uma gramática.</p>
        </div>
      </header>
      <main className="app">
        <nav className="abas" aria-label="Seções">
          {ABAS.map((a) => (
            <button
              key={a.id}
              className={a.id === aba ? 'aba ativa' : 'aba'}
              aria-current={a.id === aba}
              onClick={() => setAba(a.id)}
            >
              {a.nome}
            </button>
          ))}
        </nav>
        {aba === 'glc-ap' && <AbaGlcParaAp />}
        {aba === 'ap-glc' && <AbaApParaGlc />}
        {aba === 'sim' && <AbaSimulador />}
        {aba === 'ger' && <AbaGerador />}
      </main>
    </>
  )
}
