export type Transicao = {
  de: string
  le: string
  desempilha: string
  empilha: string
  para: string
}

export type AP = {
  estados: string[]
  alfabeto: string[]
  alfabeto_pilha: string[]
  inicial: string
  finais: string[]
  transicoes: Transicao[]
}

export type Passo = {
  estado: string
  pilha: string // topo no índice 0
  restante: string
  transicao: string | null
}

export type Simulacao = {
  aceito: boolean
  passos: Passo[]
  configuracoes_exploradas: number
}

export type RespostaGlcParaAp = { ap: AP; svg: string; simulacao: Simulacao }
export type RespostaApParaGlc = {
  gramatica: string
  num_regras: number
  variavel_inicial: string
}
export type RespostaSimular = { svg: string; simulacao: Simulacao }
export type RespostaGerar = { cadeias: string[]; derivacoes: string[][]; interrompidas?: number }

export type ModoGeracao = 'aleatorio' | 'sistematico'
