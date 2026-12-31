"""Negative controls for the assembly owner-boundary check."""
import unittest
from pathlib import Path
import check_console_owners as owners


class Boundaries(unittest.TestCase):
    def setUp(self):
        self.bank = Path(__file__).resolve().parents[1] / 'src/banked'

    def test_current_contract(self):
        self.assertEqual(len(owners.validate(self.bank)), 6)

    def test_application_cannot_import_private_ccp(self):
        name = 'application-services.inc'
        source = (self.bank / name).read_text() + '\n        CALL CCP_DISPATCH\n'
        with self.assertRaisesRegex(ValueError, 'undeclared imports'):
            owners.validate(self.bank, {name: source})

    def test_declaring_a_ccp_import_does_not_relax_application_boundary(self):
        name = 'application-services.inc'
        source = (self.bank / name).read_text().replace('; Imports: ', '; Imports: CCP_DISPATCH ')
        source += '\n        CALL CCP_DISPATCH\n'
        with self.assertRaisesRegex(ValueError, 'command-private imports'):
            owners.validate(self.bank, {name: source})

    def test_declaring_another_owners_private_label_is_insufficient(self):
        name = 'application-input.inc'
        source = (self.bank / name).read_text().replace('; Imports: ', '; Imports: NEXT ')
        source += '\n        CALL NEXT\n'
        with self.assertRaisesRegex(ValueError, 'private imports'):
            owners.validate(self.bank, {name: source})

    def test_absolute_call_cannot_hide_dependency(self):
        name = 'execution-checksum.inc'
        source = (self.bank / name).read_text() + '\n        CALL 04C03H\n'
        with self.assertRaisesRegex(ValueError, 'declared named operation'):
            owners.validate(self.bank, {name: source})

    def test_hidden_include_cannot_hide_dependency(self):
        name = 'application-input.inc'
        source = (self.bank / name).read_text() + '\n        INCLUDE session.inc\n'
        with self.assertRaisesRegex(ValueError, 'undeclared include'):
            owners.validate(self.bank, {name: source})

    def test_staged_warm_association_is_named(self):
        name = 'warm-return.inc'
        source = (self.bank / name).read_text().replace('        CALL PDSWARM',
                       '        CALL ASSOC_RETURN\n        CALL PDSWARM')
        self.assertEqual(owners.validate(self.bank, {name: source})[name]['owner'], 'recovery')


if __name__ == '__main__':
    unittest.main()
