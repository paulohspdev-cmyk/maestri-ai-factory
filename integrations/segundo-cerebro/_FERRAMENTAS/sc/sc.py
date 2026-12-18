"""sc - CLI do Segundo Cerebro.  python -I sc.py <cmd> [--vault PATH] [--json]
Exit: 0 ok / 1 achados com erro / 2 uso."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common  # noqa: E402
from common import Result, Vault, real_vault_default, setup_stdout  # noqa: E402


def build_parser():
    common_p = argparse.ArgumentParser(add_help=False)
    common_p.add_argument('--vault', default=None, help='raiz do vault (padrao: pasta pai de _FERRAMENTAS)')
    common_p.add_argument('--json', action='store_true', help='saida em JSON')
    common_p.add_argument('--quiet', '-q', action='store_true', help='nao listar avisos/info (so erros e resumo)')
    ap = argparse.ArgumentParser(prog='sc', description='Ferramentas do Segundo Cerebro')
    sp = ap.add_subparsers(dest='cmd', required=True)

    def add(name, help_, **kw):
        return sp.add_parser(name, parents=[common_p], help=help_, **kw)
    for n, h in (('estrutura', 'pastas vs taxonomia'), ('metadados', 'regras R01-R08 por nota'), ('ids', 'ids duplicados'),
                 ('duplicados', 'nomes (R02) e conteudo duplicado'), ('links', 'quebrados/ambiguos/orfas/relacoes'),
                 ('anexos', 'anexos referenciados/orfaos/duplicados'), ('consistencia', 'MOCs, templates e Bases')):
        add(n, h)
    s = add('segredos', 'varredura de credenciais (regex local)')
    s.add_argument('--ferramentas', action='store_true', help='tambem executa gitleaks e semgrep')
    s.add_argument('--sem-ips', action='store_true', help='nao avisar sobre IPv4')
    s = add('saude', 'agrega tudo e grava relatorio')
    s.add_argument('--ferramentas', action='store_true')
    s.add_argument('--sem-ips', action='store_true')
    s.add_argument('--sem-relatorio', action='store_true')
    s.add_argument('--saida', default=None, help='pasta do relatorio (padrao _QUALIDADE/relatorios)')
    s = add('backup', 'ZIP versionado + sha256 + manifesto + registro append-only')
    s.add_argument('--dest', default=None)
    s.add_argument('--registro', default=None, help='backups.jsonl (padrao <vault>/_QUALIDADE/backups.jsonl)')
    s.add_argument('--registro-externo', default=None, help='copia fora do vault (padrao <dest>/registro-hashes.jsonl)')
    s.add_argument('--manter', type=int, default=None, help='retencao: manter os N backups mais recentes')
    s = add('restaurar-teste', 'restaura em pasta descartavel e confere')
    s.add_argument('--dest', default=None)
    s.add_argument('--zip', default=None)
    s.add_argument('--manter-copia', action='store_true')
    s.add_argument('--hash-esperado', default=None, help='sha256 do ZIP obtido por canal independente (ex.: copia do registro)')
    s.add_argument('--registro', default=None, help='backups.jsonl a consultar (padrao <vault>/_QUALIDADE/backups.jsonl)')
    s.add_argument('--registro-externo', default=None, help='registro-hashes.jsonl FORA do vault (padrao: ao lado do ZIP)')
    s.add_argument('--max-entradas', type=int, default=None)
    s.add_argument('--max-bytes', type=int, default=None, help='limite do total descomprimido')
    s.add_argument('--max-razao', type=float, default=None, help='razao maxima descomprimido/comprimido')
    s = add('cobertura', 'valida o registro de cobertura e gera matriz/lacunas (dry-run por padrao)')
    s.add_argument('--apply', action='store_true')
    add('verificar-instalacao', 'Obsidian, git, gitleaks, semgrep, MCP')
    s = add('reparar', 'propoe/aplica correcoes (dry-run por padrao)')
    s.add_argument('--apply', action='store_true')
    s.add_argument('--saida', default=None)
    s = add('newid', 'previa de id novo (sem --apply nada e reservado; --apply reserva no ledger, irreversivel)')
    s.add_argument('tipo')
    s.add_argument('--quantidade', type=int, default=1)
    s.add_argument('--apply', action='store_true', help='reserva de fato (grava no ledger; id nunca sera reutilizado)')
    s = add('nova-nota', 'cria nota a partir do template')
    s.add_argument('tipo')
    s.add_argument('titulo')
    s.add_argument('--cat', default=None)
    s.add_argument('--sub', default=None)
    s.add_argument('--apply', action='store_true')
    return ap


def dispatch(name):
    import importlib
    table = {'estrutura': 'cmd_estrutura', 'metadados': 'cmd_metadados', 'ids': 'cmd_ids', 'duplicados': 'cmd_duplicados',
             'links': 'cmd_links', 'anexos': 'cmd_anexos', 'segredos': 'cmd_segredos', 'saude': 'cmd_saude',
             'consistencia': 'cmd_consistencia', 'verificar-instalacao': 'cmd_instalacao', 'reparar': 'cmd_reparar',
             'newid': 'newid', 'nova-nota': 'cmd_novanota', 'cobertura': 'cmd_cobertura'}
    if name in table:
        return importlib.import_module(table[name]).run
    import cmd_backup
    return {'backup': cmd_backup.run_backup, 'restaurar-teste': cmd_backup.run_restore}[name]


def main(argv=None):
    setup_stdout()
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as e:
        return 2 if e.code not in (0, None) else 0
    root = args.vault or real_vault_default()
    try:
        v = Vault(root)
    except SystemExit as e:
        print(e, file=sys.stderr)
        return 2
    try:
        r = dispatch(args.cmd)(v, args)
    except SystemExit as e:
        print(e, file=sys.stderr)
        return 2
    except Exception as e:  # erro inesperado: nunca silencioso
        import traceback
        traceback.print_exc()
        print('ERRO INTERNO em %s: %s' % (args.cmd, e), file=sys.stderr)
        return 2
    if r.findings and any(f.regra == 'USO' for f in r.findings):
        for f in r.findings:
            print(f.line(), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({'cmd': r.cmd, 'erros': r.n_erros, 'avisos': r.n_avisos, 'dados': r.data,
                          'achados': [f.to_dict() for f in r.findings]}, ensure_ascii=False, indent=1, default=str))
    else:
        for f in r.findings:
            if args.quiet and f.nivel != 'erro':
                continue
            print(f.line())
        print('== %s: %d erro(s), %d aviso(s) ==' % (r.cmd, r.n_erros, r.n_avisos))
    return 1 if r.n_erros else 0


if __name__ == '__main__':
    sys.exit(main())
