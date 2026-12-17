"""Utilitarios de teste. Todos os dados sao SINTETICOS e vivem em D:\\SC-Sandbox\\tests."""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SC_DIR = os.path.join(os.path.dirname(HERE), 'sc')
SC_PY = os.path.join(SC_DIR, 'sc.py')
sys.path.insert(0, SC_DIR)

import gen_sintetico  # noqa: E402
import sc as sc_cli  # noqa: E402

SANDBOX = gen_sintetico.SANDBOX
TESTS_DIR = os.path.join(SANDBOX, 'tests')


def make_vault(n=480, seed=7):
    os.makedirs(TESTS_DIR, exist_ok=True)
    d = tempfile.mkdtemp(prefix='v-', dir=TESTS_DIR)
    gen_sintetico.generate(d, n, seed)
    return d


def rm_tree(d):
    if os.path.realpath(d).lower().startswith(os.path.realpath(TESTS_DIR).lower() + os.sep):
        shutil.rmtree(d, ignore_errors=True)


def sc(vault, *argv):
    """Executa o CLI em-processo. Retorna (exit_code, json_dict)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = sc_cli.main(list(argv) + ['--vault', vault, '--json'])
    out = buf.getvalue()
    try:
        data = json.loads(out)
    except ValueError:
        data = {'raw': out, 'achados': [], 'erros': -1, 'avisos': -1}
    return code, data


def msgs(data, regra=None, nivel=None):
    return [a for a in data['achados'] if (regra is None or a['regra'] == regra) and (nivel is None or a['nivel'] == nivel)]


def notes_of(vault, tipo=None):
    out = []
    for dp, dn, fn in os.walk(vault):
        dn[:] = [d for d in dn if not d.startswith('_') and not d.startswith('.')]
        for f in fn:
            if f.endswith('.md') and not f.startswith('MOC ') and f != '00 Início.md':
                p = os.path.join(dp, f)
                if tipo is None:
                    out.append(p)
                    continue
                with open(p, encoding='utf-8') as fh:
                    if ('tipo: %s\n' % tipo) in fh.read():
                        out.append(p)
    return sorted(out)


def edit(path, old, new, count=1):
    with open(path, encoding='utf-8', newline='') as f:
        t = f.read()
    assert old in t, (old, path)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(t.replace(old, new, count))


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
