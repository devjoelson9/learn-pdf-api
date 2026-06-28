# API de Leitura de Edital em PDF

## O que é a API

Esta API recebe um edital em PDF e transforma o conteúdo em uma lista organizada.

Em vez de ler o edital inteiro manualmente, você envia o arquivo e a API tenta encontrar:

- Disciplinas
- Assuntos de cada disciplina

No final, ela devolve essas informações em formato estruturado.

## Como funciona

A API segue estes passos:

1. Recebe o PDF por upload.
2. Lê o texto do arquivo.
3. Limpa o texto para remover ruídos.
4. Procura a parte do conteúdo programático.
5. Identifica as disciplinas.
6. Identifica os assuntos de cada disciplina.
7. Retorna tudo organizado.

## Entrada (input)

Você envia:

- Um arquivo PDF de edital

Endpoint principal:

- POST /api/edital/parse

Campo do arquivo:

- arquivo_pdf

## Saída (output)

A API retorna um JSON com o resultado do processamento.

Exemplo simples:

```json
{
  "success": true,
  "disciplinas": [
    {
      "nome": "Português",
      "assuntos": [
        "Ortografia",
        "Pontuação",
        "Crase"
      ]
    },
    {
      "nome": "Matemática",
      "assuntos": [
        "Porcentagem",
        "Regra de três"
      ]
    }
  ]
}
```

## Exemplo simples de uso

Exemplo com curl:

```bash
curl -X POST "http://localhost:8000/api/edital/parse" \
  -F "arquivo_pdf=@edital.pdf"
```

Se o PDF estiver correto, a resposta terá success igual a true e a lista de disciplinas com seus assuntos.
