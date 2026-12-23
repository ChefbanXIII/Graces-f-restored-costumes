import argparse, hashlib, io, os, shutil, sys, traceback, urllib.request, zipfile
from . import build, game, ps3
from .catalog import COSTUMES

VERSION = '1.3.1'
BEPINEX = 'https://github.com/BepInEx/BepInEx/releases/download/v5.4.23.2/BepInEx_win_x64_5.4.23.2.zip'
BEPINEX_SHA = 'f752ce4e838f4c305b9da1404b6745f2cff23b8bfd494f79f0c84d0a01f59b46'
ROOT = getattr(sys, '_MEIPASS', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def pick(title, file=False):
    try:
        import tkinter
        from tkinter import filedialog
        w = tkinter.Tk(); w.withdraw(); w.attributes('-topmost', True)
        r = filedialog.askopenfilename(title=title, filetypes=[('Zip', '*.zip')]) if file else filedialog.askdirectory(title=title)
        w.destroy(); return r or None
    except Exception:
        return input(title + ' : ').strip('" ') or None


def yes(q):
    return input(q + '\n  y = yes, n = no / o = oui, n = non : ').strip().lower() in ('y', 'yes', 'o', 'oui')


def install_loader(root):
    if os.path.exists(os.path.join(root, 'BepInEx', 'core', 'BepInEx.dll')):
        return
    print('Downloading BepInEx (official release)...')
    with urllib.request.urlopen(BEPINEX, timeout=60) as r:
        d = r.read()
    if hashlib.sha256(d).hexdigest() != BEPINEX_SHA:
        raise RuntimeError('BepInEx download is corrupted')
    if os.path.exists(os.path.join(root, 'winhttp.dll')):
        raise RuntimeError('winhttp.dll already exists in the game folder: another mod loader is installed')
    z = zipfile.ZipFile(io.BytesIO(d))
    for n in z.namelist():
        if n != 'changelog.txt':
            z.extract(n, root)


def main():
    a = argparse.ArgumentParser(prog='graces_costumes', description='Restores the PS3 costume DLC missing from Tales of Graces f Remastered, from your own dump.')
    a.add_argument('--game', help='game folder'); a.add_argument('--dlc', action='append', help='folder or zip with your decrypted PS3 DLC (repeatable)')
    a.add_argument('--hd', help="optional: zip of V's 'Wii_PS3 DLC Ports' mod (upscaled textures, BoA costume)")
    a.add_argument('--only', action='append', choices=[c['folder'] for c in COSTUMES]); a.add_argument('--out', help='write the costumes there instead of installing them')
    a.add_argument('--list', action='store_true', help='only show which DLC were found'); a.add_argument('--uninstall', action='store_true'); a.add_argument('--version', action='version', version=VERSION)
    o = a.parse_args(); auto = o.game or o.dlc or o.uninstall
    print('Tales of Graces f - Restored Costumes %s\n' % VERSION)
    root = o.game or game.find_steam_game() or pick('Tales of Graces f Remastered folder / Dossier du jeu')
    if not root:
        raise SystemExit('Game not found.')
    print('Game: %s' % root); home = os.path.join(root, 'BepInEx', 'plugins', 'RestoredCostumes')
    if o.uninstall:
        shutil.rmtree(home, ignore_errors=True); print('Removed. BepInEx itself was left in place.'); return
    G = game.Game(root); src = o.dlc
    if not src:
        print('Select the folder that holds your decrypted PS3 DLC (contentsNNNB / contentsNNND files).\nChoisis le dossier de tes DLC PS3 dechiffres.')
        p = pick('PS3 DLC folder / Dossier des DLC PS3'); src = [p] if p else []
        if not src:
            raise SystemExit('No folder selected.')
        if not o.hd and yes("\nOptional: do you have V's mod (Wii_PS3 DLC Ports zip, voeu.neocities.org)? It gives sharper textures and Cheria's BoA costume.\nFacultatif : as-tu le zip du mod de V ? Il donne des textures plus nettes et la tenue BoA de Cheria."):
            o.hd = pick("V's mod (zip)", True)
    D = ps3.Dump(src); hd = build.HD(o.hd) if o.hd else None; todo = []
    print('\nDLC found / DLC trouves :')
    for c in COSTUMES:
        ok = bool(hd and hd.folder(c['outfits'][0]['hd'])) if c.get('hd_only') else all(D.record(x['pcc']) for x in c['outfits'])
        print('  [%s] %s' % ('x' if ok else ' ', c['addon']['en']))
        if ok and (not o.only or c['folder'] in o.only):
            todo.append(c)
    if D.encrypted:
        print('\n%d DLC file(s) are still encrypted and were skipped: decrypt them with your own console keys first.' % D.encrypted)
    if o.list or not todo:
        print('\nNothing to build.' if not todo else ''); return
    out = o.out or os.path.join(home, 'costumes'); os.makedirs(out, exist_ok=True)
    print('\nReading the game...'); T = build.Tools(G, print); taken = G.asset_ids(); bad = []
    for c in todo:
        print('  %s' % c['addon']['en'])
        try:
            for x in c['outfits']:
                if x['model'] in taken or G.read('dlc/contents%03db.edat' % c['slot'][0]):
                    raise RuntimeError('this slot is now used by the game')
            build.costume(T, c, D, hd, out, print)
        except PermissionError:
            raise SystemExit('A file is in use: close the game and try again. / Ferme le jeu et recommence.')
        except Exception as e:
            bad.append(c['addon']['en']); print('    FAILED: %s' % e); shutil.rmtree(os.path.join(out, c['folder'] + '.tmp'), ignore_errors=True)
            if os.environ.get('DEBUG'):
                traceback.print_exc()
    if not o.out:
        install_loader(root); shutil.copyfile(os.path.join(ROOT, 'plugin', 'RestoredCostumes.dll'), os.path.join(home, 'RestoredCostumes.dll'))
    print('\nDone: %d costume DLC ready%s.' % (len(todo) - len(bad), ', %d failed (%s)' % (len(bad), ', '.join(bad)) if bad else ''))
    if not auto:
        input('\nPress Enter to close.')


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        pass
    except SystemExit as e:
        if isinstance(e.code, str) and len(sys.argv) == 1:
            print('\n' + e.code); input('\nPress Enter to close.'); sys.exit(1)
        raise
    except Exception:
        traceback.print_exc()
        if len(sys.argv) == 1:
            input('\nPress Enter to close.')
        sys.exit(1)
