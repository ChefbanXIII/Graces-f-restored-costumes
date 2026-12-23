/// <summary>Texts shown in the game, in the order of its own languages.
/// Japanese: the lines heard in the voices. Other languages use the names and terms of the official translation.</summary>
public static class Texts
{
    static readonly string[] Order = { "ja", "en", "de", "fr", "es", "it", "ru", "kr", "tc", "sc" };

    /// <summary>all = the ten versions separated by '|', '/' = new line; a single version is used everywhere</summary>
    public static string Pick(string all, string language)
    {
        string[] t = all.Split('|');
        int i = System.Array.IndexOf(Order, language);
        return (t.Length == 1 ? t[0] : t[i < 0 ? 1 : i]).Replace('/', '\n');
    }

    public const string Notes = "♪ ♪ ♪",
    Haseo1 = "強くなったな、/あの頃よりもずっと…|You've come a long way/since those days...|Du bist stark geworden.../Viel stärker als damals.|Tu as sacrément progressé/depuis tout ce temps...|Te has hecho fuerte.../Mucho más que en aquel entonces.|Sei diventato forte.../Molto più di allora.|Ты стал сильнее.../Намного сильнее, чем тогда.|강해졌구나,/그때보다 훨씬…|你變強了，/比那時候強多了……|你变强了，/比那时候强多了……",
    Haseo2 = "強くなるしかなかったんです…、/教官のおかげです。|I had to.../But I owe it all to you, Captain.|Mir blieb keine andere Wahl.../Danke für alles, Hauptmann.|Il a bien fallu.../Mais je vous dois tout, capitaine.|No me quedaba otra.../Gracias por todo, capitán.|Non avevo altra scelta.../Grazie di tutto, capitano.|У меня не было выбора.../Спасибо за все, капитан.|강해질 수밖에 없었습니다…/교관님 덕분입니다.|我只能變強……/這都多虧了教官。|我只能变强……/这都多亏了教官。",
    Party1 = "今度、バロニアのパーティーに/君たちを招待したい。|You're all invited/to a party in Barona.|Ich möchte euch alle/zu einer Feier in Barona einladen.|Vous êtes tous invités/à la fête de Barona.|Me gustaría invitaros/a una fiesta en Barona.|Vorrei invitarvi tutti/a una festa a Barona.|Хочу пригласить вас всех/на праздник в Бароне.|다음 바로니아 파티에/너희를 초대하고 싶어.|下次巴羅尼亞的宴會，/我想邀請你們參加。|下次巴罗尼亚的宴会，/我想邀请你们参加。",
    Party2 = "え～！？/私たちで、ですか？|Huh?! You mean us?|Was?! Wirklich wir?|Hein ?! Nous, vraiment ?|¡¿Eh?! ¿Nosotras?|Eh?! Proprio noi?|Что?! Мы?|네에?! 저희가요?|咦！？我們嗎？|咦！？我们吗？",
    Party3 = "きらめくステージに/私も立ちたい？|Do I get to go up/on the sparkly stage too?|Darf ich auch auf/die glitzernde Bühne?|Je pourrai monter sur la scène/qui brille, moi aussi ?|¿Yo también podré subir/al escenario brillante?|Potrò salire anch'io/sul palco scintillante?|А мне тоже можно будет выйти/на сверкающую сцену?|반짝이는 무대에/나도 설 수 있어?|我也可以站上/閃亮的舞台嗎？|我也可以站上/闪亮的舞台吗？",
    Party4 = "じゃあ、さっそく/４人で練習だね！|Then what are we waiting for?/Time for all four of us to rehearse!|Dann nichts wie los!/Wir vier müssen proben!|Alors, en piste !/On répète tous les quatre !|¡Pues manos a la obra!/¡A ensayar los cuatro!|Allora al lavoro!/Proviamo tutti e quattro!|Тогда за дело!/Репетируем вчетвером!|그럼 당장/넷이서 연습하자!|那我們四個人/馬上來練習吧！|那我们四个人/马上来练习吧！",
    Party5 = "うん！|Yeah!|Ja!|Oui !|¡Sí!|Sì!|Да!|응!|嗯！|嗯！",
    Party6 = "色々待ちたまえ！|Wait! At least/let me explain!|Moment! Lasst mich das/doch erst erklären!|Attendez ! Laissez-moi au moins/vous expliquer !|¡Esperad! ¡Al menos/dejad que os lo explique!|Aspettate! Lasciatemi/almeno spiegare!|Постойте! Дайте мне хотя бы/все объяснить!|잠깐! 여러모로/좀 기다려 줘!|等等！/至少聽我說明一下！|等等！/至少听我说明一下！",
    Suzaku = "自分は、/アスベル・ラントですから。|I'm Asbel Lhant, after all.|Ich bin eben Asbel Lhant.|Je suis Asbel Lhant, après tout.|Al fin y al cabo,/soy Asbel Lhant.|Dopotutto,/io sono Asbel Lhant.|Я ведь Асбел Лант.|저는 아스벨 란트니까요.|因為我是/艾斯貝爾・蘭特。|因为我是/艾斯贝尔・兰特。",
    CC = "見つけた…/私の…|I finally found it... My...|Gefunden.../Mein...|Enfin, je l'ai trouvé... Mon...|Lo he encontrado.../Mi...|L'ho trovato.../Il mio...|Нашла.../Мой...|찾았다…/나의…|找到了……/我的……|找到了……/我的……",
    Kallen1 = "私、ちょっと前まで/病弱設定だったんで……|Until recently, my character/was supposed to be sickly...|Bis vor Kurzem war meine Figur/als kränklich angelegt...|Jusqu'à il y a peu, mon personnage/était censé être maladif...|Hasta hace poco, se suponía/que mi personaje era enfermizo...|Fino a poco fa, il mio personaggio/doveva essere malaticcio...|Еще недавно мой персонаж/был болезненным по сценарию...|저, 얼마 전까지/병약한 설정이었거든요…|我不久之前/還是體弱多病的設定……|我不久之前/还是体弱多病的设定……",
    Kallen2 = "病弱設定？！|Supposed to be?!|Als kränklich angelegt?!|Censé ?!|¡¿Se suponía?!|Doveva?!|По сценарию?!|병약한 설정?!|體弱多病的設定！？|体弱多病的设定！？",
    Toro = "あのね～パスカルね～/イリオモテヤマネコになるのが夢なのにゃ～|When I grow up,/I wanna be a wildcat, meow!|Wenn ich groß bin,/werde ich eine Wildkatze, miau!|Moi, plus tard,/je serai un chat sauvage, miaou !|¡De mayor quiero ser/un gato montés, miau!|Da grande voglio essere/un gatto selvatico, miao!|Когда вырасту,/стану дикой кошкой, мяу!|있잖아~ 파스칼은~/산고양이가 되는 게 꿈이다냥~|那個啊～帕絲可的夢想/是變成山貓喵～|那个啊～帕丝可的梦想/是变成山猫喵～",
    Zero = "アップルグミを売っていいのは、/売られる覚悟のある奴だけだ！|If you're going to sell Apple Gels,/you'd better be ready to be sold yourself!|Wer Apfelgummis verkauft, muss auch/bereit sein, selbst verkauft zu werden!|Pour vendre des gelées de pomme,/il faut être prêt à se faire vendre soi-même !|¡Quien venda perlas de manzana debe estar/dispuesto a que lo vendan a él!|Chi vende gelatine alla mela/dev'essere pronto a farsi vendere!|Продавать яблочное желе вправе лишь тот,/кто готов быть проданным сам!|애플 젤리를 팔아도 되는 건/팔릴 각오가 있는 자뿐이다!|有資格賣蘋果軟糖的，/只有做好被賣覺悟的人！|有资格卖苹果软糖的，/只有做好被卖觉悟的人！",
    // Battle Music Playlist
    Normal = "通常バトル|Normal Battle|Normaler Kampf|Combat normal|Combate normal|Battaglia normale|Обычный бой|일반 배틀|一般戰鬥|普通战斗",
    Precog = "プリコグ|Precog|Precog|Precog|Precog|Precog|Precog|Precog|Precog|Precog";
}
