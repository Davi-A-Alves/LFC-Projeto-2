type Props = { itens: { titulo: string; texto: string }[] }

export default function Conceitos({ itens }: Props) {
  return (
    <section className="conceitos" aria-label="Conceitos demonstrados">
      {itens.map((c) => (
        <div className="conceito" key={c.titulo}>
          <b>{c.titulo}</b>
          <span>{c.texto}</span>
        </div>
      ))}
    </section>
  )
}
