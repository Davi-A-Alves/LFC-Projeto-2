import axios from 'axios'
import type {
  AP,
  ModoGeracao,
  RespostaApParaGlc,
  RespostaGerar,
  RespostaGlcParaAp,
  RespostaSimular,
} from './tipos'

const http = axios.create({ baseURL: 'http://localhost:8000' })

// Transforma qualquer erro do axios em uma mensagem para mostrar na tela.
export function mensagemDeErro(erro: unknown): string {
  if (axios.isAxiosError(erro)) {
    if (!erro.response) {
      return 'API offline: rode uvicorn api:app --reload --port 8000'
    }
    const detalhe = erro.response.data?.detail
    if (typeof detalhe === 'string') return detalhe
    return `Erro ${erro.response.status} da API.`
  }
  return 'Erro inesperado.'
}

export async function glcParaAp(gramatica: string, cadeia: string) {
  const r = await http.post<RespostaGlcParaAp>('/glc-para-ap', { gramatica, cadeia })
  return r.data
}

export async function apParaGlc(ap: AP) {
  const r = await http.post<RespostaApParaGlc>('/ap-para-glc', { ap })
  return r.data
}

export async function simular(ap: AP, cadeia: string) {
  const r = await http.post<RespostaSimular>('/simular', { ap, cadeia })
  return r.data
}

export async function gerar(
  gramatica: string,
  modo: ModoGeracao,
  quantidade: number,
  max_tamanho: number,
) {
  const r = await http.post<RespostaGerar>('/gerar', {
    gramatica,
    modo,
    quantidade,
    max_tamanho,
  })
  return r.data
}
