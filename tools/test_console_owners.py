"""Negative controls for the assembly owner-boundary check."""
import unittest
import tempfile
import shutil
from pathlib import Path
import check_console_owners as owners


class Boundaries(unittest.TestCase):
    def setUp(self):
        self.bank = Path(__file__).resolve().parents[1] / 'src/banked'

    def test_current_contract(self):
        self.assertEqual(len(owners.validate(self.bank)), 9)

    def test_prefix_is_closed_even_to_declared_dependencies(self):
        name = 'warm-prefix.inc'
        for symbol in ('CCP_BOOTCMD', 'CS_CANCEL', 'CPXHEAD', 'ECP_STATE', 'PDSWARM',
                       'CCP_DATA', 'SYS', 'ASSOC_RETURN', 'CLEAN', 'LINEBUF'):
            with self.subTest(symbol=symbol):
                source = (self.bank / name).read_text().replace('; Imports: ', '; Imports: '+symbol+' ')
                with self.assertRaisesRegex(ValueError, 'interface changed'):
                    owners.validate(self.bank, {name: source+'        CALL '+symbol+'\n'})

    def test_prefix_cannot_hide_an_operand_or_skip_a_guard(self):
        name = 'warm-prefix.inc'
        source = (self.bank / name).read_text()
        for op in ('LD A,(03CF8H)', 'CALL 01E06H', 'JP (HL)', 'X EQU 01E06H',
                   'LD A,(ENTRYGUARD+1)', 'include session.inc', 'DB 0', ''):
            with self.subTest(op=op), self.assertRaisesRegex(ValueError, 'warm prefix'):
                owners.validate(self.bank, {name: source.replace('CALL CHECKVIEW', op)})

    def test_recovery_exits_cannot_declare_shell_imports(self):
        for name in ('warm-return.inc', 'warm-cancel.inc'):
            source = (self.bank/name).read_text().replace('; Imports: ', '; Imports: CS_CANCEL ')
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'recovery imports'):
                owners.validate(self.bank, {name: source+'        CALL CS_CANCEL\n'})

    def test_no_early_session_entry_or_handoff(self):
        name = 'session-return.inc'
        source = (self.bank/name).read_text()
        for label in ('WSETTLE:', 'WHANDOFF:'):
            with self.subTest(label=label), self.assertRaisesRegex(ValueError, 'boundary changed'):
                owners.validate(self.bank, {name: source.replace(label, 'CALL CS_CANCEL\n'+label)})

    def test_staged_replay_binding_and_body(self):
        with tempfile.TemporaryDirectory() as tmp:
            bank = Path(tmp)
            for file in (*owners.FRAGMENTS, 'console.mac', 'console-entries.inc'):
                shutil.copy(self.bank/file, bank/file)
            replay = bank/'replay.mac'
            shutil.copy(self.bank/'drivers/replay.mac', replay)
            name = 'warm-prefix.inc'
            source = 'REPLAY_INPUT EQU 00F84H\n'+(bank/name).read_text().replace(
                'LD A,(UB_STACK)', 'CALL REPLAY_INPUT')
            owners.validate(bank, {name: source})
            with self.assertRaisesRegex(ValueError, 'binding'):
                owners.validate(bank, {name: source.replace('00F84H', '01E06H')})
            replay.write_text(replay.read_text().replace('(STACK)', '(03CF8H)'))
            with self.assertRaisesRegex(ValueError, 'replay contract'):
                owners.validate(bank, {name: source})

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
        name = 'session-return.inc'
        source = (self.bank / name).read_text().replace('        CALL PDSWARM',
                       '        CALL ASSOC_RETURN\n        CALL PDSWARM')
        self.assertEqual(owners.validate(self.bank, {name: source})[name]['owner'], 'session')


if __name__ == '__main__':
    unittest.main()
