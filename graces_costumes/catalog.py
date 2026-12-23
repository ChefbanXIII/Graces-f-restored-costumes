"""Costumes that can be restored. No game data here: only names, ids and free slots.

slot  = (DLC number, display order), all unused by the Steam version.
pcc   = costume index the PS3 DLC refers to; it is also how a DLC is recognised.
"""
STUBS = {  # shipped costume used as a template for the prefab: name -> (archive pack, model asset id)
    'ASBE00L': ('btl/acf/pcc009.acf', 1002035), 'SOFI00L': ('btl/acf/pcc031.acf', 1002067), 'JURI00L': ('btl/acf/pcc069.acf', 1002135),
    'PAST00L': ('btl/acf/pcc107.acf', 1002179), 'RICA00O': ('btl/acf/pcc127.acf', 1002213)}

# packs whose materials/textures may be reused (all present in every copy of the game)
DONORS = [5, 6, 8, 9, 11, 30, 31, 33, 66, 68, 69, 84, 86, 105, 106, 107, 124, 125, 127, 1, 2, 3, 21, 22, 23, 61, 62, 63, 81, 101, 102, 103, 121, 122]


def _c(folder, slot, addon_en, addon_fr, outfits, **k):
    return dict(folder=folder, slot=slot, addon=dict(en=addon_en, fr=addon_fr), outfits=outfits, **k)


def _o(pcc, code, stub, model, tex, title, en, fr, den, dfr, hd):
    return dict(pcc=pcc, code=code, stub=stub, model=model, tex=tex, title=title, name=dict(en=en, fr=fr), desc=dict(en=den, fr=dfr), hd=hd)


COSTUMES = [
    _c('asbel_suzaku', (85, 47), "Asbel's Suzaku Costume", 'Asbel : Tenue de Suzaku', [
        _o(7, 'ASBE00J', 'ASBE00L', 1002033, [10001792, 10001793, 10001795, 10001796], 166, 'Suzaku Kururugi', 'Suzaku Kururugi', "Asbel's Suzaku Kururugi costume title.\nWear Suzaku's outfit from Code Geass.", 'Titre à costume pour Asbel. Mettez-vous dans la\npeau de Suzaku Kururugi de Code Geass.', 'Asbel (Code Geass) over Leon'),
    ]),
    _c('asbel_haseo', (52, 27), "Asbel's Haseo Costume", 'Asbel : Tenue de Haseo', [
        _o(10, 'ASBE00N', 'ASBE00L', 1002036, 10099100, 167, '.hack//Haseo', '.hack//Haseo', "Asbel's .hack//Haseo costume title.\nStep into Haseo's shoes from .hack.", 'Titre à costume pour Asbel. Mettez-vous dans la\npeau de Haseo de .hack.', 'Asbel (dot Hack) over Leon'),
    ]),
    _c('sophie_cc', (53, 48), "Sophie's C.C. Costume", 'Sophie : Tenue de C.C.', [
        _o(29, 'SOFI00J', 'SOFI00L', 1099001, 10099110, 336, 'C.C.', 'C.C.', "Sophie's C.C. costume title.\nWear C.C.'s outfit from Code Geass.", 'Titre à costume pour Sophie. Mettez-vous dans la\npeau de C.C. de Code Geass.', 'Sophie (Code Geass) over Anise'),
    ]),
    _c('cheria_kallen', (54, 49), "Cheria's Kallen Costume", 'Cheria : Tenue de Kallen', [
        _o(67, 'JURI00J', 'JURI00L', 1002133, 10099120, 641, 'Kallen Kozuki', 'Kallen Kozuki', "Cheria's Kallen Kozuki costume title.\nWear Kallen's outfit from Code Geass.", 'Titre à costume pour Cheria. Mettez-vous dans la\npeau de Kallen Kozuki de Code Geass.', 'Cheria (Code Geass) over Natalia'),
    ]),
    _c('richard_zero', (55, 50), "Richard's Zero Costume", 'Richard : Tenue de Zero', [
        _o(123, 'RICA00J', 'RICA00O', 1002209, 10099130, 1076, 'Zero', 'Zero', "Richard's Zero costume title.\nWear Zero's outfit from Code Geass.", 'Titre à costume pour Richard. Mettez-vous dans la\npeau de Zero de Code Geass.', 'Richard (Code Geass) over Judas'),
    ]),
    _c('sophie_miku', (56, 51), "Sophie's Miku Costumes", 'Sophie : Tenues de Miku', [
        _o(27, 'SOFI00M', 'SOFI00L', 1099002, 10099140, 337, 'Hatsune Miku', 'Hatsune Miku', "Sophie's Hatsune Miku costume title.\nSophie becomes Hatsune Miku!", 'Titre à costume pour Sophie.\nSophie se transforme en Hatsune Miku !', 'Sophie (Miku) over Anise'),
        _o(28, 'SOFI01M', 'SOFI00L', 1099003, 10099150, 338, "Miku's Clothes", 'Habits de Miku', "Sophie's Miku's Clothes costume title.\nShe's just borrowing the outfit for a while.", 'Titre à costume pour Sophie.\nElle emprunte juste les habits de Miku.', "Sophie (Miku's Clothes) over Anise"),
    ], addon_desc=dict(en="Sophie's Hatsune Miku and Miku's Clothes\ncostume titles.", fr='Titres à costume pour Sophie :\nHatsune Miku et Habits de Miku.')),
    _c('pascal_toro', (57, 52), "Pascal's Toro Costume", 'Pascal : Tenue de Toro', [
        _o(108, 'PAST00N', 'PAST00L', 1099004, 10099160, 947, 'Toro', 'Toro', "Pascal's Toro costume title.\nShe looks adorable in a Toro suit, meow!", 'Titre à costume pour Pascal.\nElle est adorable en costume de Toro, miaou !', 'Pascal (Toro) over Harold'),
    ]),
    _c('sophie_eri', (65, 24), "Sophie's Idol Costume", "Sophie : Tenue d'idole", [
        _o(26, 'SOFI00I', 'SOFI00L', 1099005, 10099170, 335, 'Idolmaster Eri', 'Idolmaster Eri', "Sophie's Idolmaster Eri costume title.\nWear Eri's outfit from The Idolmaster.", "Titre à costume pour Sophie. Mettez-vous dans la\npeau d'Eri de The Idolmaster.", 'Sophie (Idolmaster) over Anise'),
    ]),
    _c('cheria_ryo', (66, 25), "Cheria's Idol Costume", "Cheria : Tenue d'idole", [
        _o(65, 'JURI00I', 'JURI00L', 1099006, 10099180, 640, 'Idolmaster Ryo', 'Idolmaster Ryo', "Cheria's Idolmaster Ryo costume title.\nWear Ryo's outfit from The Idolmaster.", 'Titre à costume pour Cheria. Mettez-vous dans la\npeau de Ryo de The Idolmaster.', 'Cheria (Idolmaster) over Natalia'),
    ]),
    _c('pascal_ai', (67, 26), "Pascal's Idol Costume", "Pascal : Tenue d'idole", [
        _o(104, 'PAST00I', 'PAST00L', 1099007, 10099190, 946, 'Idolmaster Ai', 'Idolmaster Ai', "Pascal's Idolmaster Ai costume title.\nWear Ai's outfit from The Idolmaster.", "Titre à costume pour Pascal. Mettez-vous dans la\npeau d'Ai de The Idolmaster.", 'Pascal (Idolmaster) over Harold'),
    ]),
    _c('cheria_boa', (80, 86), "Cheria's BoA Costume", 'Cheria : Tenue de BoA', [
        _o(74, 'JURI00B', 'JURI00L', 1099008, 10099200, 642, 'Songstress', 'Chanteuse', "Cheria's Songstress costume title.\nWear the singer BoA's outfit.", 'Titre à costume pour Cheria. Mettez-vous dans la\npeau de la chanteuse BoA.', 'Cheria (BoA) over Natalia'),
    ], tail_from=67, hd_only=True, ja=dict(title='歌姫', desc='シェリア衣装称号「歌姫」\nBoAの衣装が楽しめます。', addon='シェリア「BoA」衣装称号')),
]

from .names import complete  # noqa: E402
complete(COSTUMES)
