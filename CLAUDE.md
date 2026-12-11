# Tarmatambo antiguo — cópia pública do atlas

A função deste repositório é acadêmica: um recurso eticamente referenciado para o
trabalho com a comunidade de Tarmatambo. Cada imagem leva referência e link à fonte.

Desde 2026-12-11 este repositório publica, pelo GitHub Pages, uma cópia estática e
só de leitura do atlas "Tarmatambo antiguo" (ES · PT · EN):
https://gbianchi-pixel.github.io/tt-jkqlaydv8g/

O link é aberto mas temporário: endereço difícil de adivinhar (o antigo,
/tarmatambo/, deixou de valer) e `noindex` na página. Não divulgar o endereço;
para tirar do ar, tornar o repositório privado.

A fonte é o atlas no claude.ai, que continua no ar:
https://claude.ai/artifact/SkRegLxqFoHUfnDzqhFXYK
Gerador do atlas: ~/tarmatambo-dossie/atlas-es/tools/build_rev.py → out_rev/atlas.html.

Até 2026-12-11 o repositório publicava outra página, a galeria "Tarmatambo en
imágenes" (artefato 53a85a48-…, de 2/11/2026). Ela está no histórico do git;
`_ferramentas/gerar_publica.py`, `restritos.json` e `extras.json` são dela.

## Atualizar depois de mudanças no atlas

Não edite `index.html`, `acervo/`, `mini/` nem as pastas copiadas à mão.

1. No atlas: exportar a base (botão do dono na portada), salvar em
   ~/tarmatambo-dossie/atlas-es/snapshot/tarmatambo_base.json e rodar
   `tools/build_rev.py`, para que out_rev/atlas.html traga a base atual.
2. Montar dois JSON: os arquivos do artefato {caminho servido: caminho local}
   (conferidos por sha256 com list_files) e as imagens do acervo
   {id do asset: caminho local} (conferidas por sha256 com list_assets;
   o que faltar, baixar com read_asset).
3. Rodar, na raiz do repositório:
   `~/.venvs/office/bin/python _ferramentas/gerar_atlas.py --atlas ~/tarmatambo-dossie/atlas-es --arquivos A.json --assets B.json`
4. Testar localmente (servidor estático), conferir `git status`, commit em `main`
   em português e `git push`.

## O que fica de fora ou só em miniatura (regras em gerar_atlas.py)

- Só miniatura de 360 px, com link para a fonte: quai Branly (Reichlen),
  Sessarego, von Hagen, Matos, Ministerio de Cultura (Milla 2023 e planos),
  Loja Alania, o trabalho estudantil da Universidad Continental (Scribd) e
  Flickr/YouTube com todos os direitos reservados.
- Fora: Reichlen 6620, 2922, 2573 e 2574 (pessoas identificáveis, "não publicar
  sem consulta"), Milla foto 6 (enterros, contexto funerário), Matos 2002 fig. 5
  foto 1 (tecelão identificável) e a ficha do Sendero (sid_sendero).
- Notas internas saem: frases com caminhos locais, e-mails, Drive, Gmail.
- A portada usa Uhle nº 687 (IAI) no lugar de Reichlen 6620.
