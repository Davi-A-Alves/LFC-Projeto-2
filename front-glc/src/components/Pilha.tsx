type Props = { pilha: string }

// Coluna vertical: o topo da pilha (índice 0) fica em cima.
export default function Pilha({ pilha }: Props) {
  const simbolos = pilha.split('')
  return (
    <div className="pilha" aria-label={`Pilha: ${pilha || 'vazia'}`}>
      <span className="rotulo">Pilha (topo em cima)</span>
      {simbolos.length === 0 && <span className="pilha-vazia">vazia</span>}
      {simbolos.map((s, i) => (
        <span key={i} className={i === 0 ? 'caixa topo' : 'caixa'}>
          {s}
        </span>
      ))}
    </div>
  )
}
