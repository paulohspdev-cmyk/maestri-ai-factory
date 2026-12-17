"""backup (ZIP versionado + .sha256 + manifesto) e restaurar-teste (extrai em pasta descartavel, confere hashes,
roda estrutura+metadados na copia)."""
import hashlib
import json
import os
import re
import shutil
import tempfile
import time
import zipfile
from datetime import datetime

import common
from common import Result, sha256_file, SC_VERSION

DEFAULT_DEST = r'D:\Backups\SegundoCerebro'
EXCL_DIRS = {'.git', '__pycache__', '.trash', '.maestri', 'cache', '.cache', 'node_modules'}
NAME_RE = re.compile(r'^sc-(\d{8}-\d{6})(\.zip|\.zip\.sha256|\.manifest\.json)$')


def _excluded(rel_parts, name):
    if any(p in EXCL_DIRS for p in rel_parts):
        # .obsidian/cache (pasta) ja coberta por 'cache'
        return True
    if rel_parts and rel_parts[0] == '.obsidian' and re.match(r'^workspace.*\.json$', name):
        return True
    if name.endswith(('.pyc', '.tmp')) or '.sc-tmp-' in name:
        return True
    return False


def collect_dirs(root):
    out = []
    for dp, dn, fn in os.walk(root):
        rel_dir = os.path.relpath(dp, root)
        parts = [] if rel_dir == '.' else rel_dir.replace('\\', '/').split('/')
        dn[:] = sorted(d for d in dn if not _excluded(parts + [d], '') and not os.path.islink(os.path.join(dp, d)))
        for d in dn:
            out.append('/'.join(parts + [d]))
    return out


def collect(root):
    out = []
    for dp, dn, fn in os.walk(root):
        rel_dir = os.path.relpath(dp, root)
        parts = [] if rel_dir == '.' else rel_dir.replace('\\', '/').split('/')
        dn[:] = sorted(d for d in dn if not _excluded(parts + [d], '') and not os.path.islink(os.path.join(dp, d)))
        for f in sorted(fn):
            if _excluded(parts, f):
                continue
            p = os.path.join(dp, f)
            if os.path.islink(p):
                continue
            out.append((p, '/'.join(parts + [f])))
    return out


def do_backup(v, dest, manter=None, now=None, r=None, registro=None, registro_externo=None):
    r = r or Result('backup')
    os.makedirs(dest, exist_ok=True)
    stamp = (now or datetime.now()).strftime('%Y%m%d-%H%M%S')
    base = os.path.join(dest, 'sc-%s' % stamp)
    zpath, mpath, spath = base + '.zip', base + '.manifest.json', base + '.zip.sha256'
    if os.path.exists(zpath):
        r.erro('BKP', zpath, 'backup com este carimbo ja existe (aguarde 1s)')
        return r
    files = collect(v.root)
    manifest = {'versao_sc': SC_VERSION, 'criado': datetime.now().isoformat(timespec='seconds'),
                'vault': os.path.basename(v.root), 'arquivos': []}
    tmpz = zpath + '.partial'
    total = 0
    with zipfile.ZipFile(tmpz, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p, rel in files:
            try:
                h = sha256_file(p)
                st = os.stat(p)
            except OSError as e:
                r.aviso('BKP', rel, 'ignorado (nao consegui ler): %s' % e)
                continue
            manifest['arquivos'].append({'caminho': rel, 'sha256': h, 'bytes': st.st_size})
            total += st.st_size
            z.write(p, rel)
        manifest['diretorios'] = collect_dirs(v.root)
        for dname in manifest['diretorios']:
            z.writestr(dname + '/', '')
        manifest['total_arquivos'] = len(manifest['arquivos'])
        manifest['total_bytes'] = total
        z.writestr('MANIFEST.json', json.dumps(manifest, ensure_ascii=False, indent=1))
    os.replace(tmpz, zpath)
    with open(mpath, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    zh = sha256_file(zpath)
    with open(spath, 'w', encoding='utf-8', newline='\n') as f:
        f.write('%s  %s\n' % (zh, os.path.basename(zpath)))
    reg = registro or os.path.join(v.root, '_QUALIDADE', 'backups.jsonl')
    os.makedirs(os.path.dirname(reg), exist_ok=True)
    with open(reg, 'a', encoding='utf-8', newline='\n') as f:  # append-only
        f.write(json.dumps({'quando': datetime.now().isoformat(timespec='seconds'), 'zip': os.path.basename(zpath),
                            'sha256': zh, 'arquivos': len(manifest['arquivos']), 'bytes': total, 'versao_sc': SC_VERSION,
                            'guardar_fora': GUARDAR_FORA % (zh, os.path.basename(zpath))},
                           ensure_ascii=False) + '\n')
        f.flush()
        os.fsync(f.fileno())
    r.data['registro'] = reg
    ext = registro_externo or os.path.join(dest, 'registro-hashes.jsonl')  # copia FORA do vault (mesma pasta dos backups)
    with open(ext, 'a', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps({'quando': datetime.now().isoformat(timespec='seconds'), 'zip': os.path.basename(zpath),
                            'sha256': zh}, ensure_ascii=False) + '\n')
        f.flush()
        os.fsync(f.fileno())
    r.data['registro_externo'] = ext
    r.data.update({'zip': zpath, 'sha256': zh, 'manifesto': mpath, 'arquivos': len(manifest['arquivos']),
                   'bytes_zip': os.path.getsize(zpath)})
    r.info('BKP', zpath, '*** GUARDE FORA DA MAQUINA (papel, outro PC, cofre): sha256 %s  %s ***' % (zh, os.path.basename(zpath)))
    r.info('BKP', zpath, 'Sem esse hash guardado fora, o backup so tem protecao contra corrupcao acidental. '
                         'Na restauracao: sc.py restaurar-teste --zip %s --hash-esperado <hash guardado>' % os.path.basename(zpath))
    r.info('BKP', zpath, 'backup criado: %d arquivos, %d bytes (zip %d bytes), sha256 %s' % (
        len(manifest['arquivos']), total, os.path.getsize(zpath), zh))
    if manter:
        prune(dest, manter, r)
    return r


def prune(dest, manter, r):
    stamps = sorted({m.group(1) for f in os.listdir(dest) for m in [NAME_RE.match(f)] if m})
    old = stamps[:-manter] if manter > 0 else []
    for s in old:
        for suf in ('.zip', '.zip.sha256', '.manifest.json'):
            p = os.path.join(dest, 'sc-%s%s' % (s, suf))
            if os.path.exists(p):
                os.unlink(p)
        r.info('BKP', 'sc-%s' % s, 'retencao: backup antigo removido (manter=%d)' % manter)


def latest_zip(dest):
    zs = sorted(f for f in os.listdir(dest) if re.match(r'^sc-\d{8}-\d{6}\.zip$', f))
    return os.path.join(dest, zs[-1]) if zs else None


GUARDAR_FORA = 'GUARDE FORA DA MAQUINA: sha256 %s (%s); restaure com --hash-esperado'
MAX_ENTRADAS = 200000
MAX_BYTES = 16 << 30
MAX_RAZAO = 200.0


def _registro_hash(registro, zname):
    if not registro or not os.path.isfile(registro):
        return None
    h = None
    with open(registro, encoding='utf-8') as f:
        for l in f:
            try:
                e = json.loads(l)
            except ValueError:
                continue
            if e.get('zip') == zname:
                h = e.get('sha256')
    return h


def _check_conjunto_exato(z, infos, r):
    """Entradas do ZIP == arquivos/diretorios do manifesto (sem extras, sem ausentes, sem duplicatas)."""
    nomes = [i.filename for i in infos]
    if len(set(nomes)) != len(nomes):
        r.erro('RST', '', 'ZIP com entradas duplicadas - recusado')
        return False
    mi = [i for i in infos if i.filename == 'MANIFEST.json']
    if len(mi) != 1:
        r.erro('RST', '', 'MANIFEST.json ausente no ZIP')
        return False
    if mi[0].file_size > (256 << 20):
        r.erro('RST', 'MANIFEST.json', 'manifesto grande demais - recusado')
        return False
    with z.open(mi[0]) as f:
        raw = f.read(mi[0].file_size + 1)
    if len(raw) > mi[0].file_size:
        r.erro('RST', 'MANIFEST.json', 'manifesto maior que o declarado - recusado')
        return False
    try:
        man = json.loads(raw.decode('utf-8'))
        decl = {e['caminho']: e for e in man['arquivos']}
    except (ValueError, KeyError, TypeError) as e:
        r.erro('RST', 'MANIFEST.json', 'manifesto ilegivel: %s' % e)
        return False
    arq = {i.filename: i for i in infos if not i.is_dir() and i.filename != 'MANIFEST.json'}
    dirs = {i.filename.rstrip('/') for i in infos if i.is_dir()}
    ok = True
    for n in sorted(set(arq) - set(decl)):
        r.erro('RST', n, 'entrada do ZIP NAO consta no manifesto (arquivo extra) - recusado')
        ok = False
    for n in sorted(set(decl) - set(arq)):
        r.erro('RST', n, 'arquivo do manifesto AUSENTE no ZIP')
        ok = False
    for n, i in arq.items():
        if n in decl and decl[n].get('bytes') != i.file_size:
            r.erro('RST', n, 'tamanho no ZIP (%d) difere do manifesto (%s)' % (i.file_size, decl[n].get('bytes')))
            ok = False
    ddecl = set(man.get('diretorios', []))
    for n in sorted(dirs - ddecl):
        r.erro('RST', n, 'diretorio do ZIP NAO consta no manifesto')
        ok = False
    for n in sorted(ddecl - dirs):
        r.erro('RST', n, 'diretorio do manifesto AUSENTE no ZIP')
        ok = False
    return ok


def safe_extract(z, td, r, max_entradas, max_bytes, max_razao):
    """Valida entradas/tamanho/razao ANTES de extrair e extrai em streaming com contagem real de bytes."""
    infos = z.infolist()
    tot_u = sum(i.file_size for i in infos)
    tot_c = sum(i.compress_size for i in infos) or 1
    if len(infos) > max_entradas:
        r.erro('RST', '', 'ZIP com %d entradas (limite %d) - recusado antes de extrair' % (len(infos), max_entradas))
        return False
    if tot_u > max_bytes:
        r.erro('RST', '', 'ZIP descomprimiria %d bytes (limite %d) - recusado antes de extrair' % (tot_u, max_bytes))
        return False
    if tot_u / tot_c > max_razao and tot_u > (1 << 20):
        r.erro('RST', '', 'razao de compressao %.0f:1 (limite %.0f:1) - possivel zip bomb, recusado antes de extrair' % (tot_u / tot_c, max_razao))
        return False
    if not _check_conjunto_exato(z, infos, r):
        return False
    real = 0
    base = os.path.realpath(td)
    for i in infos:
        dst = os.path.realpath(os.path.join(td, i.filename))
        if not (dst == base or dst.startswith(base + os.sep)):
            r.erro('RST', i.filename, 'entrada de ZIP tenta escapar da pasta de extracao')
            return False
        if i.is_dir():
            os.makedirs(dst, exist_ok=True)
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        n = 0
        with z.open(i) as src, open(dst, 'wb') as out:
            while True:
                b = src.read(1 << 20)
                if not b:
                    break
                n += len(b)
                real += len(b)
                if n > i.file_size or real > max_bytes:
                    r.erro('RST', i.filename, 'conteudo real excede o tamanho declarado/limite - abortado (cabecalho forjado?)')
                    return False
                out.write(b)
    return True


def _check_registros(zpath, zh, hash_esperado, registro, externo, r):
    """Exige concordancia: hash do ZIP == registro do vault == registro externo (e == --hash-esperado, se dado).
    Registro ausente e erro, salvo se --hash-esperado (canal independente) foi informado (entao vira aviso)."""
    nome = os.path.basename(zpath)
    ok = True
    if hash_esperado:
        if hash_esperado.strip().lower() != zh:
            r.erro('RST', zpath, 'sha256 do ZIP diverge do --hash-esperado (canal independente): esperado %s, obtido %s' % (hash_esperado.strip().lower(), zh))
            r.data['autenticidade'] = 'FALHOU (hash informado diverge)'
            return False
        r.info('RST', zpath, 'sha256 confere com o hash esperado informado (canal independente)')
    externo_informado = bool(externo)
    r.data['autenticidade'] = 'NAO VERIFICADA'
    if hash_esperado:
        r.data['autenticidade'] = 'confirmada pelo hash informado'
    elif externo_informado:
        r.data['autenticidade'] = 'confirmada pelo registro externo informado'
    else:
        r.aviso('RST', zpath, 'sem --hash-esperado e sem --registro-externo: so detecta corrupcao acidental; NAO autentica o backup '
                              '(quem escreve no vault e na pasta de backups forja um conjunto consistente)')
    externo = externo or os.path.join(os.path.dirname(os.path.abspath(zpath)), 'registro-hashes.jsonl')
    hs = {}
    for rotulo, caminho in (('registro do vault', registro), ('registro externo', externo)):
        h = _registro_hash(caminho, nome)
        hs[rotulo] = h
        if h is None:
            (r.aviso if hash_esperado else r.erro)('RST', zpath, 'hash deste backup nao consta no %s (%s)' % (rotulo, caminho or 'ausente'))
            ok = ok and bool(hash_esperado)
        elif h.lower() != zh:
            r.erro('RST', zpath, 'sha256 do ZIP diverge do %s (esperado %s, obtido %s)' % (rotulo, h, zh))
            ok = False
        else:
            r.info('RST', zpath, 'sha256 confere com o %s' % rotulo)
    a, b = hs['registro do vault'], hs['registro externo']
    if a and b and a.lower() != b.lower():
        r.erro('RST', zpath, 'registro do vault e registro externo DISCORDAM (%s != %s)' % (a, b))
        ok = False
    if not ok:
        r.data['autenticidade'] = 'FALHOU (registros)'
    return ok


def restore_test(zpath, r, keep=False, workdir=None, hash_esperado=None, registro=None, max_entradas=None, max_bytes=None, max_razao=None, registro_externo=None):
    """Valida o zip em copia descartavel. Retorna Result com erros se qualquer verificacao falhar."""
    if not os.path.isfile(zpath):
        r.erro('RST', zpath, 'zip inexistente')
        return r
    spath = zpath + '.sha256'
    zh = sha256_file(zpath)
    if not _check_registros(zpath, zh, hash_esperado, registro, registro_externo, r):
        return r
    if os.path.isfile(spath):
        with open(spath, encoding='utf-8') as f:
            exp = f.read().split()[0].strip().lower()
        if exp != zh:
            r.erro('RST', zpath, 'sha256 do ZIP diverge do arquivo .sha256 (esperado %s, obtido %s)' % (exp, zh))
            return r
        r.info('RST', zpath, 'sha256 do ZIP confere (%s)' % zh)
    else:
        r.erro('RST', spath, 'arquivo .sha256 ausente')
        return r
    td = tempfile.mkdtemp(prefix='sc-restore-', dir=workdir)
    r.data['copia'] = td
    try:
        try:
            with zipfile.ZipFile(zpath) as z:
                if not safe_extract(z, td, r, max_entradas or MAX_ENTRADAS, max_bytes or MAX_BYTES, max_razao or MAX_RAZAO):
                    return r
        except (zipfile.BadZipFile, OSError, EOFError, zlib_error()) as e:
            r.erro('RST', zpath, 'ZIP corrompido/ilegivel: %s' % e)
            return r
        with open(os.path.join(td, 'MANIFEST.json'), encoding='utf-8') as f:
            man = json.load(f)
        nbad = 0
        for ent in man['arquivos']:
            p = os.path.join(td, ent['caminho'])
            if not os.path.isfile(p):
                r.erro('RST', ent['caminho'], 'arquivo do manifesto ausente na restauracao')
                nbad += 1
                continue
            if sha256_file(p) != ent['sha256']:
                r.erro('RST', ent['caminho'], 'hash diverge do manifesto (arquivo corrompido)')
                nbad += 1
        for dname in man.get('diretorios', []):
            if not os.path.isdir(os.path.join(td, dname)):
                r.erro('RST', dname, 'diretorio do manifesto ausente na restauracao')
                nbad += 1
        r.info('RST', td, 'conferidos %d arquivos: %d divergencias' % (len(man['arquivos']), nbad))
        if nbad == 0:
            v2 = common.Vault(td)
            v2._schema, v2._tax = None, None
            import cmd_estrutura, cmd_metadados
            for mod in (cmd_estrutura, cmd_metadados):
                rr = mod.run(v2, None)
                r.data['%s_erros' % rr.cmd] = rr.n_erros
                if rr.n_erros:
                    for f in rr.findings[:20]:
                        if f.nivel == 'erro':
                            r.findings.append(f)
                r.info('RST', rr.cmd, 'na copia restaurada: %s -> %d erro(s), %d aviso(s)' % (rr.cmd, rr.n_erros, rr.n_avisos))
    finally:
        r.info('RST', zpath, 'autenticidade: %s' % r.data.get('autenticidade', 'NAO VERIFICADA'))
        if not keep:
            shutil.rmtree(td, ignore_errors=True)
            r.data['copia_removida'] = not os.path.exists(td)
    return r


def zlib_error():
    import zlib
    return zlib.error


def run_backup(v, args):
    dest = args.dest or DEFAULT_DEST
    return do_backup(v, dest, manter=args.manter, registro=getattr(args, 'registro', None),
                     registro_externo=getattr(args, 'registro_externo', None))


def run_restore(v, args):
    r = Result('restaurar-teste')
    dest = args.dest or DEFAULT_DEST
    z = args.zip or (latest_zip(dest) if os.path.isdir(dest) else None)
    if not z:
        r.erro('RST', dest, 'nenhum backup encontrado')
        return r
    reg = args.registro or os.path.join(v.root, '_QUALIDADE', 'backups.jsonl')
    return restore_test(z, r, keep=args.manter_copia, hash_esperado=args.hash_esperado, registro=reg,
                        registro_externo=getattr(args, 'registro_externo', None),
                        max_entradas=args.max_entradas, max_bytes=args.max_bytes, max_razao=args.max_razao)
