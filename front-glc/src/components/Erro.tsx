export default function Erro({ mensagem }: { mensagem: string }) {
  if (!mensagem) return null
  return (
    <div className="erro" role="alert">
      {mensagem}
    </div>
  )
}
