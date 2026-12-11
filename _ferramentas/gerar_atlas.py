#!/usr/bin/env python3
"""Gera a cópia pública (estática, só leitura) do atlas "Tarmatambo antiguo".

Fonte: a página publicada do atlas no claude.ai (gerada por
~/tarmatambo-dossie/atlas-es/tools/build_rev.py em out_rev/atlas.html), que já
traz a base embutida (TT.SNAP). Sem o runtime do claude.ai, a página cai sozinha
nessa cópia só-leitura.

Uso (rodar com ~/.venvs/office/bin/python):
  python _ferramentas/gerar_atlas.py --atlas ~/tarmatambo-dossie/atlas-es \
      --arquivos LIVEFILES.json --assets ASSETS_LOCAL.json [--ordem ORDEM.json]

--arquivos  JSON {caminho servido: caminho local} dos arquivos do artefato
--assets    JSON {id do asset: caminho local da imagem}
--ordem     JSON {id da figura: {campo: valor}} com correções do banco ao vivo

Padrão (pedido de Guilherme, 2026-12-11): cópia integral, igual ao atlas no claude.ai.
Com --filtrar, valem as regras abaixo (versão "como a galeria", também de 2026-12-11):
- acervos de restritos.json, Flickr/YouTube com todos os direitos reservados e
  o trabalho estudantil do Scribd: só miniatura (360 px), com link para a fonte;
- fora: fotos marcadas "não publicar sem consulta", contexto funerário a
  decidir, a ficha do Sendero;
- notas internas (caminhos locais, e-mails, Drive, Gmail) saem do texto.
"""
import argparse, json, re, shutil
from pathlib import Path
from PIL import Image

REPO = Path(__file__).resolve().parent.parent

RESTR_PREF = ('reichlen_', 'sessarego_', 'vonhagen', 'matos_', 'matos1998_', 'matos2002_',
              'milla2023_', 'min_', 'loja2017_', 'ucont2018_')
EXCLUIR = {'reichlen_6620', 'reichlen_2922', 'reichlen_2573', 'reichlen_2574',
           'milla2023_foto6', 'matos2002_fig5_foto1'}
REFS_FORA = {'sid_sendero'}
PRIV = re.compile(r'~/|Downloads|Desktop|Google Drive|Google Fotos|Gmail|e-?mail|correo|@|'
                  r'AnthroCollections|conta pessoal|cuenta personal|personal account|docling|ChatGPT',
                  re.I)
SUFIXO = {'licenca': ' — só miniatura nesta página; ver a fonte.',
          'licenca_es': ' — solo miniatura en esta página; ver la fuente.',
          'licenca_en': ' — thumbnail only on this page; see the source.'}


def limpa(txt):
    if not isinstance(txt, str) or not PRIV.search(txt):
        return txt
    linhas = []
    for ln in txt.split('\n'):
        partes = re.split(r'(?<=[.;])\s+', ln)
        boas = [p for p in partes if not PRIV.search(p)]
        if boas or not ln.strip():
            linhas.append(' '.join(boas))
    return '\n'.join(linhas).strip()


def restrita(fid, f):
    return fid.startswith(RESTR_PREF) or (f.get('licenca') or '').startswith('Todos os direitos')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--atlas', required=True)
    ap.add_argument('--arquivos', required=True)
    ap.add_argument('--assets', required=True)
    ap.add_argument('--ordem')
    ap.add_argument('--limpar', action='store_true', help='só tirar notas internas (caminhos locais, e-mails); visual igual ao claude.ai')
    ap.add_argument('--sem-slides', action='store_true', help='portada com a foto fixa original (sem a rotação de três fotos)')
    ap.add_argument('--filtrar', action='store_true', help='aplicar as restrições (padrão: cópia integral, igual ao claude.ai)')
    a = ap.parse_args()
    global EXCLUIR, REFS_FORA, limpa, restrita
    if not a.filtrar:
        EXCLUIR, REFS_FORA = set(), set()
        if not a.limpar:
            limpa = lambda t: t
        restrita = lambda fid, f: False
    atlas = Path(a.atlas).expanduser()
    s = (atlas / 'out_rev/atlas.html').read_text(encoding='utf8')
    arquivos = json.loads(Path(a.arquivos).read_text())
    assets = json.loads(Path(a.assets).read_text())
    ordem = json.loads(Path(a.ordem).read_text()) if a.ordem else {}

    i = s.index('TT.SNAP=') + 8
    snap, fim = json.JSONDecoder().raw_decode(s[i:])
    fim += i

    for d in ('mini', 'acervo'):
        shutil.rmtree(REPO / d, ignore_errors=True)
        (REPO / d).mkdir()

    figs, nmini, nfora = {}, 0, 0
    for fid, f in snap['figuras'].items():
        if fid in EXCLUIR:
            nfora += 1
            continue
        f = {k: limpa(v) for k, v in f.items() if not ((a.filtrar or a.limpar) and k == 'arquivo_original')}
        f.update(ordem.get(fid, {}))
        if f.get('asset'):
            src = Path(assets[f['asset']])
        else:
            src = Path(arquivos[f['arquivo']]) if f.get('arquivo') in arquivos else None
        if restrita(fid, f):
            im = Image.open(src).convert('RGB')
            im.thumbnail((360, 360))
            im.save(REPO / 'mini' / f'{fid}.jpg', quality=72)
            f['arquivo'] = f'mini/{fid}.jpg'
            f.pop('asset', None)
            for k, suf in SUFIXO.items():
                if f.get(k):
                    f[k] += suf
            nmini += 1
        elif f.get('asset'):
            shutil.copy(src, REPO / 'acervo' / f"{f['asset']}.jpg")
            f['arquivo'] = f"acervo/{f['asset']}.jpg"
            f.pop('asset')
        figs[fid] = f
    snap['figuras'] = figs
    snap['referencias'] = {k: {c: limpa(v) for c, v in r.items()}
                           for k, r in snap['referencias'].items() if k not in REFS_FORA}
    snap['cronologia'] = {k: {c: limpa(v) for c, v in r.items()} for k, r in snap['cronologia'].items()}
    js = json.dumps(snap, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    s = s[:i] + js + s[fim:]

    if a.filtrar:
      # portada: a foto de entrada (Reichlen 6620) não vai a público; entra Uhle 687 (IAI)
      n = s.count("'reichlen_6620'") + s.count('data-pt-fig="reichlen_6620"')
      s = s.replace("x.id==='reichlen_6620'", "x.id==='uhle_687'").replace('data-pt-fig="reichlen_6620"', 'data-pt-fig="uhle_687"')
      s = s.replace('<b>c. 1951</b> ', '<b>1899</b> ')
      s = s.replace("{pt:'Henry Reichlen: canal de pedra ao lado do caminho calçado',es:'Henry Reichlen: canal de piedra junto al camino empedrado',en:'Henry Reichlen: stone-lined canal beside the paved road'}",
                    "{pt:'Max Uhle: o vale, a encosta em terraços e as ruínas',es:'Max Uhle: el valle, la ladera en terrazas y las ruinas',en:'Max Uhle: the valley, the terraced slope and the ruins'}")
      assert "'reichlen_6620'" not in s.replace('"reichlen_6620"', ''), 'portada ainda aponta para Reichlen 6620'

    else:
        n = 0
    if not a.sem_slides and not a.filtrar and 'pt-show' not in s:  # o atlas já traz a rotação desde 2026-12-11
        novo = (Path(__file__).parent / 'portada_slides.js').read_text(encoding='utf8').rstrip('\n') + '\n'
        s, k = re.subn(r'  function parPortada\(\)\{.*?\n.*?\n', lambda m: novo, s)
        assert k == 3, f'parPortada encontrada {k} vezes'
    # fora dos buscadores
    # a página do claude.ai não traz <head> nem charset (o servidor manda no cabeçalho)
    s = ('<!doctype html><meta charset="utf-8">'
         '<meta name="viewport" content="width=device-width,initial-scale=1">'
         '<meta name="robots" content="noindex, nofollow, noarchive, noimageindex">'
         # miniaturas não se ampliam no visualizador
         '<style>[hidden]:not([hidden=until-found i]){display:none!important}'  # regra que o runtime do claude.ai injeta
         '.pt-show{display:grid}.pt-show>.pt-sl{grid-area:1/1;opacity:0;transition:opacity .9s;pointer-events:none}.pt-show>.pt-sl.on{opacity:1;pointer-events:auto}@media (prefers-reduced-motion: reduce){.pt-show>.pt-sl{transition:none}}'
         'img[src^="mini/"]{max-width:360px!important;max-height:360px!important;'
         'width:auto!important;height:auto!important;image-rendering:auto}</style>\n' + s)
    (REPO / 'index.html').write_text(s, encoding='utf8')

    # arquivos do artefato (mapa, ladrilhos, fontes, figuras locais, miniaturas)
    usados = {f['arquivo'] for f in figs.values() if f.get('arquivo')}
    for servido, local in arquivos.items():
        if servido.startswith('fig/') and servido not in usados:
            continue
        dst = REPO / servido
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(local, dst)

    # folhas de miniaturas: apagar as células das figuras excluídas
    m = re.search(r'TT\.SP=(\{.*?\});', s)
    sp = json.loads(m.group(1))
    for fid in EXCLUIR:
        p = sp['i'].get(fid)
        if not p:
            continue
        fp = REPO / 'thumbs' / f's{p[0]}.webp'
        im = Image.open(fp).convert('RGB')
        w, h = im.width / sp['C'], im.height / sp['R']
        im.paste((40, 44, 70), (round(p[1] * w), round(p[2] * h), round((p[1] + 1) * w), round((p[2] + 1) * h)))
        im.save(fp, quality=80)
    print(f'figuras {len(figs)} (miniatura {nmini}, fora {nfora}); refs {len(snap["referencias"])}; '
          f'cronologia {len(snap["cronologia"])}; portada trocada ({n} ocorrências)')


if __name__ == '__main__':
    main()
