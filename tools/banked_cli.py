"""Generate Banked front ends using Standard's token scanner and help layout."""
from utility_help import query_source, SCREENS, source

SCREENS_BANKED = {
    'RSX': ('Resident Extension Management', 'RSX LIST | LOAD [d:]name[.RSX] | UNLOAD id', [
        ('LIST or /L', 'List providers and available TPA.'),
        ('LOAD [d:]name', 'Load a Banked RSX 2 package.'),
        ('[d:]name.RSX [R]', 'Load or replace using Banked syntax.'),
        ('UNLOAD id', 'Remove by service ID, not filename.'),
        ('/U [id]', 'Remove by ID or use the default slot.')]),
    'CPX': ('Command Processor Extension Management', 'CPX LIST', [
        ('LIST', 'Show fixed CCP and available TPA.'),
        ('', 'LOAD and UNLOAD are unavailable.')]),
    'CONFIG': ('System Configuration', 'CONFIG [options]', [
        ('', 'No options opens the configuration menu.'),
        ('/SHOW', 'Show active drives and image sizes.'),
        ('/STARTUP="text"', 'Set pending cold-boot command.'),
        ('/DEFAULT', 'Restore pending B0:INFO command.'),
        ('/IOBYTE=n', 'Save list route (1, 65 or 193).'),
        ('/MEDIA', 'List installed media selectors.'),
        ('/SAVE assignments', 'Save a drive map for next cold boot.'),
        ('/PROMPT [template]', 'Save or reset the prompt template.')]),
    'MOUNT': ('Disk Image Mounting', 'MOUNT [/L | /LIST] [d:]', [
        ('/L /LIST', 'Show backing images. Default is all.'),
        ('d: or [B,C,D]:', 'Select one or more drives.'),
        ('', 'No live replacement. See CONFIG /SHOW.')]),
    'DUP': ('Disk Utilities', 'DUP [operation]', [
        ('', 'No operation opens the interactive menu.'),
        ('/CHECK d:', 'Read-check a logical volume.'),
        ('/COPY s: d:', 'Overwrite and verify a matching volume.'),
        ('/FORMAT d:', 'Erase the volume, including boot tracks.'),
        ('', 'B: is protected. Y confirms writes.')]),
    'VER': ('Version Information', 'VER [/V | /BANNER]', [
        ('/V', 'Show subsystem versions and TPA.'),
        ('/BANNER', 'Display the Banked startup banner.')]),
}
def frontend(root, cmd, program):
    # This runs only in the private Banked build tree.
    SCREENS[cmd] = SCREENS_BANKED[cmd]
    identity = cmd+' 1.0.2 (Banked)'
    matcher = (root/'src/utilities/common/version.inc').read_text()
    matcher = matcher[matcher.index('UV_QUERY:\n'):]
    prefix = """        LD HL,81H
        LD A,(80H)
        LD B,A
        LD DE,UH_TEXT
        CALL UH_QUERY
        JP C,0
        LD DE,UV_TEXT
        CALL UV_QUERY
        JP C,0
        JP BKMAIN
""" + query_source(root) + matcher + source(cmd,'UH_TEXT',identity)
    prefix += f"""UV_TEXT: DB '{identity}',13,10,'  - - -',13,10
        DB ' | BetterCP/M Utilities',13,10
        DB ' | {SCREENS[cmd][0]}',13,10,'$'
BKMAIN:
"""
    if cmd in ('RSX','CPX','MOUNT','DUP','VER'):
        prefix += (root/'src/banked/cli-spaces.inc').read_text()
    if cmd in ('RSX','CPX'):
        prefix += """        LD A,(80H)
        OR A
        JR NZ,BKARGS
        LD DE,UH_TEXT
        LD C,9
        JP 5
BKARGS:
"""
    marker = '        ORG 0100H\n'
    if program.count(marker)!=1:
        raise ValueError(cmd+' entry point changed')
    return program.replace(marker, marker+prefix)
