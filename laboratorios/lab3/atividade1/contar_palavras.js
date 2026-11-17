// Conta as palavras mais frequentes do texto.txt desta atividade.
const fs = require("node:fs");
const path = require("node:path");

function contarPalavras(texto) {
  // O padrão preserva letras Unicode e ignora números e pontuação.
  const palavras = texto.toLocaleLowerCase("pt-BR").match(/[\p{L}]+/gu) ?? [];
  const frequencias = new Map();
  for (const palavra of palavras) {
    frequencias.set(palavra, (frequencias.get(palavra) ?? 0) + 1);
  }
  return frequencias;
}

function main() {
  // __dirname deixa o caminho independente da pasta em que o comando foi iniciado.
  const arquivo = path.join(__dirname, "texto.txt");
  let texto;
  try {
    texto = fs.readFileSync(arquivo, "utf8");
  } catch (erro) {
    console.error(`Não foi possível ler ${arquivo}: ${erro.message}`);
    process.exitCode = 1;
    return;
  }

  const frequencias = contarPalavras(texto);
  if (frequencias.size === 0) {
    console.log("O arquivo não contém palavras para contar.");
    return;
  }

  // Primeiro ordena por frequência decrescente; depois, alfabeticamente.
  const maisFrequentes = [...frequencias.entries()]
    .sort(([palavraA, quantidadeA], [palavraB, quantidadeB]) =>
      quantidadeB - quantidadeA || palavraA.localeCompare(palavraB, "pt-BR"),
    )
    .slice(0, 5);

  console.log(`Arquivo analisado: ${path.basename(arquivo)}`);
  console.log("Cinco palavras mais frequentes:");
  for (const [palavra, quantidade] of maisFrequentes) {
    console.log(`- ${palavra}: ${quantidade}`);
  }
}

main();
