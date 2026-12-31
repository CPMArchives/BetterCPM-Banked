"""Check the declared source boundaries of the fixed Bank 0 console veneers.

This checks assembly source dependencies, not runtime reachability or memory
safety. Run after staging as well as at the command-profile assembly boundary.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
FRAGMENTS = (
    'session-startup.inc', 'warm-cancel.inc', 'warm-prefix.inc', 'session-return.inc',
    'warm-return.inc', 'application-services.inc', 'execution-checksum.inc',
    'session-load-error.inc', 'application-input.inc',
)
OWNERS = ('session', 'recovery', 'recovery', 'session', 'recovery',
          'application', 'execution', 'session', 'application')
VECTORS = ('STARTCCP', 'AGAIN', 'PRIVATE', 'LOGIN', 'USERPRINT', 'CANCEL',
           'CHECKSUM', 'REFUSED', 'USERLINE')
ENTRY_NAMES = ('CVSTART', 'CVWARM', 'CVPRIV', 'CVLOGIN', 'CVPRINT',
               'CVCANCEL', 'CVSUM', 'CVREJECT', 'CVLINE')
REGISTERS = set('A AF B C D E H L BC DE HL SP IX IY NZ Z NC PE PO'.split())
CHILDREN = {'session-startup.inc': {'ccp-check.inc', 'console-banner.inc'}}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def symbols(source, children, name):
    definitions, references = set(), set()
    for raw in source.splitlines():
        # Strip string literals before comments; dollar text is not code.
        line = re.sub(r"'[^']*'", '', raw).split(';', 1)[0].strip()
        if not line:
            continue
        declaration = re.match(r'([A-Z][A-Z0-9_]*)(?::|\s+EQU\s)', line)
        if declaration:
            symbol = declaration[1]
            require(symbol not in definitions, f'{name}: repeated definition {symbol}')
            definitions.add(symbol)
            line = line[declaration.end():].strip()
            if ' EQU ' in declaration[0]:
                line = 'EQU ' + line
        if not line:
            continue
        instruction, _, operands = line.partition(' ')
        operands = operands.strip()
        if instruction == 'INCLUDE':
            require(operands in CHILDREN.get(name, set()), f'{name}: undeclared include {operands}')
            require(operands in children, f'{name}: unresolved include {operands}')
            more_defs, more_refs = symbols(children[operands], {}, operands)
            require(not definitions.intersection(more_defs), f'{name}: repeated include labels')
            definitions.update(more_defs)
            references.update(more_refs)
            continue
        if instruction in ('CALL', 'JP'):
            target = operands.rsplit(',', 1)[-1].strip()
            require(not re.fullmatch(r'[0-9][0-9A-F]*H?', target),
                    f'{name}: use a declared named operation instead of {target}')
        references.update(re.findall(r'(?<![\w])[A-Z_][A-Z0-9_]*', operands))
    return definitions, references - REGISTERS


def statements(source):
    return [' '.join(line.split()) for raw in source.splitlines()
            if (line := raw.partition(';')[0].strip())]


def check_prefix(source, imports, exports, bank):
    # This short straight-line sequence is closed. Checking only identifier
    # names would allow indirect jumps, numeric operands or local EQU aliases.
    expected = {'UB_STACK', 'CHECKVIEW', 'ENTRYGUARD', 'FAIL', 'VIEWBAD', 'STACKBAD'}
    require(imports == expected and exports == {'AGAIN'}, 'warm prefix: interface changed')
    replay = bank / 'replay.mac'
    staged = replay.is_file()
    code = statements(source)
    if staged:
        require(code[:1] == ['REPLAY_INPUT EQU 00F84H'], 'warm prefix: replay binding changed')
        code = code[1:]
        require(statements(replay.read_text())[:6] == [
            'ASEG', 'ORG 0F84H', 'XOR A', 'LD (018ECH),A', 'LD A,(STACK)', 'RET'],
            'warm prefix: driver replay contract changed')
    require(code == [
        'AGAIN: LD SP,07400H', 'CALL REPLAY_INPUT' if staged else 'LD A,(UB_STACK)',
        'CP 05AH', 'JP NZ,FAIL', 'CALL CHECKVIEW', 'JR NZ,VIEWBAD',
        'LD A,(ENTRYGUARD)', 'CP 05AH', 'JR NZ,STACKBAD'],
        'warm prefix: unexpected instruction or dependency')


def validate(bank, includes=None):
    bank = Path(bank)
    includes = dict(includes or {})
    wrapper = (bank / 'console.mac').read_text()
    require(statements(wrapper) == ['ASEG', 'ORG 04C00H'] +
            ['JP ' + v for v in VECTORS] + ['INCLUDE ' + f for f in FRAGMENTS] + ['END'],
            'console: fixed veneers or physical fragment order changed')
    entries = re.findall(r'^(\w+) EQU 0([0-9A-F]+)H$',
                         (bank / 'console-entries.inc').read_text(), re.M)
    require(entries == [(name, f'{0x4c00 + 3 * i:04X}') for i, name in enumerate(ENTRY_NAMES)],
            'console: fixed veneer addresses changed')
    parsed = {}
    for name, owner in zip(FRAGMENTS, OWNERS):
        source = includes.get(name, (bank / name).read_text())
        headers = {}
        for field in ('Owner', 'Exports', 'Imports'):
            found = re.findall(r'^; ' + field + r': (.+)$', source, re.M)
            require(len(found) == 1, f'{name}: missing or repeated {field}')
            headers[field] = found[0]
        require(headers['Owner'] == owner, f'{name}: owner changed')
        exports = set(headers['Exports'].split())
        imports = set(headers['Imports'].split())
        if name == 'warm-prefix.inc':
            check_prefix(source, imports, exports, bank)
        elif name == 'warm-cancel.inc':
            require(imports == {'STATE', 'SYS'}, 'cancel: recovery imports changed')
        elif name == 'warm-return.inc':
            require(imports == {'CANCEL', 'FAIL', 'LY_LERR', 'RESETDMA'},
                    'guard exits and reset: recovery imports changed')
        elif name == 'session-return.inc':
            code = statements(source)
            require(code[:4] == ['WHANDSP EQU CCP_STKTOP', 'WENTRY EQU CCP_BOOTCMD',
                                 'WSETTLE:', 'LD A,(SYS+095H)'] and
                    code[-4:] == ['CALL CLEAN', 'WHANDOFF:', 'LD SP,WHANDSP', 'JP WENTRY'],
                    'session: settlement or handoff boundary changed')
        if owner in ('application', 'execution'):
            private = {s for s in imports if s.startswith(('CCP_', 'CPX_', 'V_'))
                       or s in {'PD2', 'PDSWARM', 'COMPOSE'}}
            require(not private, f'{name}: command-private imports {sorted(private)}')
        children = {child: includes.get(child, (bank / child).read_text() if (bank / child).is_file() else '')
                    for child in CHILDREN.get(name, ())}
        # Missing build-supplied fragments must be explicit at assembly time.
        # Standalone source checks use the normal success/check defaults.
        children = {k: v or ('        JP NZ,FAIL\n' if k == 'ccp-check.inc'
                             else '        LD DE,BANNER\n') for k, v in children.items()}
        definitions, references = symbols(source, children, name)
        require(exports <= definitions, f'{name}: exports absent from source {sorted(exports - definitions)}')
        missing = references - definitions - imports
        require(not missing, f'{name}: undeclared imports {sorted(missing)}')
        parsed[name] = (definitions, exports, imports)
    # z80asm distinguishes only the first eight characters of a symbol.
    significant = {}
    for definitions, exports, imports in parsed.values():
        for symbol in definitions | exports | imports:
            prefix = symbol[:8]
            require(prefix not in significant or significant[prefix] == symbol,
                    f'console: significant-symbol collision {symbol}')
            significant[prefix] = symbol
    for name, (_, _, imports) in parsed.items():
        for other, (definitions, exports, _) in parsed.items():
            if other != name:
                hidden = imports.intersection(definitions) - exports
                require(not hidden, f'{name}: private imports from {other}: {sorted(hidden)}')
    return {name: dict(owner=owner, exports=sorted(parsed[name][1]), imports=sorted(parsed[name][2]))
            for name, owner in zip(FRAGMENTS, OWNERS)}


if __name__ == '__main__':
    import json
    print(json.dumps(validate(ROOT / 'src/banked'), indent=2))
