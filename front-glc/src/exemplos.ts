import type { AP } from './tipos'

export const EXEMPLOS_GLC = [
  { nome: 'aⁿbⁿ', texto: 'S -> a S b | &' },
  { nome: '(a|b)*', texto: 'S → aS | bS | ε' },
  { nome: 'parênteses', texto: 'S -> ( S ) S | &' },
  { nome: 'palíndromos', texto: 'S -> a S a | b S b | a | b | &' },
]

export const AP_EXEMPLO: AP = {
  estados: ['q0', 'q1', 'q2', 'q3'],
  alfabeto: ['a', 'b'],
  alfabeto_pilha: ['$', 'A'],
  inicial: 'q0',
  finais: ['q3'],
  transicoes: [
    { de: 'q0', le: '', desempilha: '', empilha: '$', para: 'q1' },
    { de: 'q1', le: 'a', desempilha: '', empilha: 'A', para: 'q1' },
    { de: 'q1', le: 'b', desempilha: 'A', empilha: '', para: 'q2' },
    { de: 'q2', le: 'b', desempilha: 'A', empilha: '', para: 'q2' },
    { de: 'q2', le: '', desempilha: '$', empilha: '', para: 'q3' },
    { de: 'q1', le: '', desempilha: '$', empilha: '', para: 'q3' },
  ],
}

export const AP_EXEMPLO_JSON = JSON.stringify(AP_EXEMPLO, null, 2)
