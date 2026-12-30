"""Host-side control window on a separate 80x24 operator PTY."""
import curses,os,sys
from pathlib import Path

def panel(screen):
    assert screen.getmaxyx()==(24,80)
    for row in range(24):
        screen.addstr(row,0,f'{row+1:02} '+'.'*74)
    screen.addstr(10,14,sys.argv[1][-50:])
    screen.move(10,23)
    screen.refresh()
    cursor=screen.getyx()
    def cells():
        return tuple(screen.inch(y,x) for y in range(24) for x in range(80))
    before=cells()
    saved=curses.newwin(24,80,0,0)
    screen.overwrite(saved)
    box=screen.derwin(6,46,8,12)
    box.erase()
    box.box()
    box.addstr(1,2,'LST suspended',curses.A_BOLD)
    box.addstr(2,2,'Skipped output will not be replayed.')
    box.addstr(4,2,'R Resume printing    Esc Stay suspended')
    box.refresh()
    assert cells()!=before
    ch=box.getch()
    saved.overwrite(screen)
    assert cells()==before
    screen.move(*cursor)
    screen.refresh()
    assert screen.getyx()==cursor
    return bytes([ch])
os.environ.update(TERM='xterm',LINES='24',COLUMNS='80')
Path('choice').write_bytes(curses.wrapper(panel))
print('PANEL CLOSED',flush=True)
