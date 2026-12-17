// Corrector ortográfico (Hunspell es) para la capa de ortografía.
// Entrada (stdin): JSON con una lista de palabras. Salida (stdout): JSON con las desconocidas.
import nspell from 'nspell'
import dictionaryEs from 'dictionary-es'

const chunks = []
for await (const c of process.stdin) chunks.push(c)
const palabras = JSON.parse(Buffer.concat(chunks).toString('utf8'))
const corrector = nspell(dictionaryEs)
const desconocidas = palabras.filter((p) => !corrector.correct(p) && !corrector.correct(p.toLowerCase()))
process.stdout.write(JSON.stringify(desconocidas))
