"""Titles and descriptions for the game languages other than English and French (those two are in catalog.py; Japanese comes
from the PS3 DLC). Sentences and character names follow the official translation of the costumes sold with the game."""

LANGS = ('de', 'es', 'it', 'ru', 'ko', 'tc', 'sc')

WEARER = {  # nominative; Russian in the genitive
    'Asbel': dict(ru='Асбела', ko='아스벨', tc='艾斯貝爾', sc='艾斯贝尔'),
    'Sophie': dict(ru='Софи', ko='소피', tc='蘇菲', sc='苏菲'),
    'Cheria': dict(ru='Шерии', ko='셰리아', tc='雪莉亞', sc='雪莉亚'),
    'Pascal': dict(ru='Паскаль', ko='파스칼', tc='帕絲可', sc='帕丝可'),
    'Richard': dict(ru='Ричарда', ko='리처드', tc='理查', sc='理查')}

GEASS = dict(_='Code Geass', ko='코드 기어스')
HACK = dict(_='.hack')
IDOL = dict(_='The Idolmaster', ko='아이돌마스터', tc='偶像大師', sc='偶像大师')

SENTENCE = dict(
    de='{who}s {title}-Kostümtitel. Schlüpf in die\nRolle von {role} aus {work}.',
    es='Título del traje de {title} para {who}.\nPonte en la piel de {role}, de {work}.',
    it='Titolo costume {title} di {who}.\nVesti i panni di {role} da {work}.',
    ru='Титул костюма «{title}» для {who}.\nПримерьте образ {role} из {work}.',
    ko='{who} 의상 칭호 「{title}」.\n{work}의 {role} 의상을 즐길 수 있습니다.',
    tc='{who}的服裝稱號「{title}」。\n可以穿著{work}中{role}的服裝。',
    sc='{who}的服装称号“{title}”。\n可以穿着{work}中{role}的服装。')
PLAIN = dict(  # one line, followed by a sentence of its own
    de='{who}s {title}-Kostümtitel.\n', es='Título del traje de {title} para {who}.\n', it='Titolo costume {title} di {who}.\n',
    ru='Титул костюма «{title}» для {who}.\n', ko='{who} 의상 칭호 「{title}」.\n', tc='{who}的服裝稱號「{title}」。\n', sc='{who}的服装称号“{title}”。\n')
ADDON = dict(
    de='{who}s {short}-Kostüm', es='Atuendo de {short} de {who}', it='Costume {short} di {who}', ru='Костюм {short} для {who}',
    ko='{who} 「{short}」 의상 칭호', tc='{who}「{short}」服裝稱號', sc='{who}“{short}”服装称号')

# folder -> (short name for the DLC list, [(title, role, work or own sentence) per outfit]); '_' = every other language
NAMES = {
    'asbel_suzaku': (dict(_='Suzaku', ru='Сузаку', ko='스자쿠', tc='朱雀', sc='朱雀'), [
        (dict(_='Suzaku Kururugi', ru='Сузаку Куруруги', ko='쿠루루기 스자쿠', tc='樞木朱雀', sc='枢木朱雀'), None, GEASS)]),
    'asbel_haseo': (dict(_='Haseo', ru='Хасео', ko='하세오'), [
        (dict(_='.hack//Haseo', ru='.hack//Хасео', ko='.hack//하세오'), dict(_='Haseo', ru='Хасео', ko='하세오'), HACK)]),
    'sophie_cc': (dict(_='C.C.'), [(dict(_='C.C.'), None, GEASS)]),
    'cheria_kallen': (dict(_='Kallen', ru='Каллен', ko='카렌', tc='卡蓮', sc='卡莲'), [
        (dict(_='Kallen Kozuki', ru='Каллен Кодзуки', ko='코즈키 카렌', tc='紅月卡蓮', sc='红月卡莲'), None, GEASS)]),
    'richard_zero': (dict(_='Zero', ru='Зеро', ko='제로'), [(dict(_='Zero', ru='Зеро', ko='제로'), None, GEASS)]),
    'sophie_miku': (dict(_='Miku', ru='Мику', ko='미쿠', tc='初音未來', sc='初音未来'), [
        (dict(_='Hatsune Miku', ru='Хацунэ Мику', ko='하츠네 미쿠', tc='初音未來', sc='初音未来'), None,
         dict(de='Sophie verwandelt sich in Hatsune Miku!', es='¡Sophie se transforma en Hatsune Miku!', it='Sophie si trasforma in Hatsune Miku!',
              ru='Софи превращается в Хацунэ Мику!', ko='소피가 하츠네 미쿠로 변신!', tc='蘇菲變身成初音未來！', sc='苏菲变身成初音未来！')),
        (dict(de='Mikus Kleidung', es='Ropa de Miku', it='Abiti di Miku', ru='Наряд Мику', ko='미쿠의 옷', tc='初音未來的衣服', sc='初音未来的衣服'), None,
         dict(de='Sie hat sich die Sachen nur kurz ausgeliehen.', es='Solo ha tomado prestada la ropa un rato.', it='Ha solo preso in prestito i vestiti per un po\'.',
              ru='Она просто ненадолго одолжила этот наряд.', ko='잠깐 옷만 빌려 입었습니다.', tc='只是暫時借來穿一下。', sc='只是暂时借来穿一下。'))]),
    'pascal_toro': (dict(_='Toro', ru='Торо', ko='토로'), [
        (dict(_='Toro', ru='Торо', ko='토로'), None,
         dict(de='Im Toro-Kostüm sieht sie zum Knuddeln aus, miau!', es='¡Está adorable con el traje de Toro, miau!', it='È adorabile vestita da Toro, miao!',
              ru='В костюме Торо она просто прелесть, мяу!', ko='토로 옷을 입은 모습이 귀엽다냥!', tc='穿上Toro服裝的樣子好可愛喵！', sc='穿上Toro服装的样子好可爱喵！'))]),
    'sophie_eri': (dict(_='Idol', es='idol', it='da idol', ru='айдола', ko='아이돌', tc='偶像', sc='偶像'), [
        (dict(_='Idolmaster Eri', ru='Idolmaster: Эри', ko='아이돌마스터 에리', tc='偶像大師 繪理', sc='偶像大师 绘理'), dict(_='Eri', ru='Эри', ko='에리', tc='繪理', sc='绘理'), IDOL)]),
    'cheria_ryo': (dict(_='Idol', es='idol', it='da idol', ru='айдола', ko='아이돌', tc='偶像', sc='偶像'), [
        (dict(_='Idolmaster Ryo', ru='Idolmaster: Ryo', ko='아이돌마스터 료', tc='偶像大師 涼', sc='偶像大师 凉'), dict(_='Ryo', ru='Ryo', ko='료', tc='涼', sc='凉'), IDOL)]),
    'pascal_ai': (dict(_='Idol', es='idol', it='da idol', ru='айдола', ko='아이돌', tc='偶像', sc='偶像'), [
        (dict(_='Idolmaster Ai', ru='Idolmaster: Аи', ko='아이돌마스터 아이', tc='偶像大師 愛', sc='偶像大师 爱'), dict(_='Ai', ru='Аи', ko='아이', tc='愛', sc='爱'), IDOL)]),
    'cheria_boa': (dict(_='BoA'), [
        (dict(de='Sängerin', es='Cantante', it='Cantante', ru='Певица', ko='가희', tc='歌姬', sc='歌姬'), None,
         dict(de='Trage das Outfit der Sängerin BoA.', es='Ponte en la piel de la cantante BoA.', it='Vesti i panni della cantante BoA.',
              ru='Примерьте образ певицы BoA.', ko='가수 BoA의 의상을 즐길 수 있습니다.', tc='可以穿著歌手BoA的服裝。', sc='可以穿着歌手BoA的服装。'))]),
}


def complete(costumes):
    """adds the other languages to the entries of the catalogue"""
    for c in costumes:
        short, outfits = NAMES[c['folder']]; w = c['folder'].split('_')[0].capitalize()
        for l in LANGS:
            who = WEARER[w].get(l, w); g = lambda d: d.get(l, d.get('_'))
            c['addon'][l] = ADDON[l].format(who=who, short=g(short)); first = None
            for o, (title, role, more) in zip(c['outfits'], outfits):
                o['name'][l] = t = g(title); t = t.replace(' ', '-') if l == 'de' else t; own = '_' not in more
                o['desc'][l] = PLAIN[l].format(who=who, title=t) + more[l] if own else SENTENCE[l].format(who=who, title=t, role=g(role or title), work=g(more))
            if 'addon_desc' in c:
                c['addon_desc'][l] = c['addon'][l] + '\n' + ' + '.join(o['name'][l] for o in c['outfits'])
