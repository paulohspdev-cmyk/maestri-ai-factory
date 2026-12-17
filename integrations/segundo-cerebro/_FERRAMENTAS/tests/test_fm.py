import unittest
import helpers  # noqa
import fm


class TestFM(unittest.TestCase):
    def test_basico(self):
        r = fm.parse_note('---\nid: SC-EQP-ABCDEFGH\ntitulo: "A: b"\naliases: [x, "y z"]\ntags:\n  - a\n  - b\nrevisado: \ncategoria: "09"\n---\ncorpo [[X]]\n')
        self.assertEqual(r.errors, [])
        d = r.data
        self.assertEqual(d['titulo'], 'A: b')
        self.assertEqual(d['aliases'], ['x', 'y z'])
        self.assertEqual(d['tags'], ['a', 'b'])
        self.assertEqual(d['revisado'], '')
        self.assertIsInstance(d['categoria'], fm.QStr)
        self.assertEqual(r.body.strip(), 'corpo [[X]]')

    def test_wikilink_lista(self):
        r = fm.parse_note('---\nrelacionados: ["[[A]]", "[[B|x]]"]\n---\n')
        self.assertEqual(r.data['relacionados'], ['[[A]]', '[[B|x]]'])
        r = fm.parse_note('---\nrelacionados: [[A]]\n---\n')
        self.assertTrue(r.errors)

    def test_erros(self):
        for bad in ('---\na: 1\na: 2\n---\n', '---\n\tx: 1\n---\n', '---\nx: {a: 1}\n---\n', '---\nsem dois pontos\n---\n',
                    '---\na: "aberta\n---\n', '---\nid: x\n'):
            r = fm.parse_note(bad)
            self.assertTrue(r.errors, bad)

    def test_sem_frontmatter(self):
        r = fm.parse_note('# so corpo\n')
        self.assertFalse(r.present)

    def test_bloco_aninhado_base(self):
        d = fm.parse_yaml('filters:\n  and:\n    - a == "x"\n    - b != "y"\nviews:\n  - type: table\n    name: "N"\n    order:\n      - file.name\n    sort:\n      - property: x\n        direction: ASC\n')
        self.assertEqual(d['views'][0]['sort'][0]['direction'], 'ASC')
        self.assertEqual(d['filters']['and'][1], 'b != "y"')

    def test_frontmatter_aninhado_rejeitado(self):
        r = fm.parse_note('---\na:\n  b: 1\n---\n')
        self.assertTrue(r.errors)


if __name__ == '__main__':
    unittest.main()
