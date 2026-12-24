# Tales of Graces f Remastered – Restored Costumes

*[Version française plus bas](#français)*

Brings the PS3 costume DLC that were left out of **Tales of Graces f Remastered (Steam)** back into the game, **built from your own PS3 DLC dump**.

- **No original game file is modified**: everything lives in `BepInEx/plugins/RestoredCostumes`.
- Only the DLC found in your dump are built. If you own two of them, you get two.

| ![Haseo, Kallen and Zero after a battle](images/group.jpg) | ![Subtitles are back in the costume scenes](images/subtitles.jpg) |
|:---:|:---:|
| Haseo, Kallen and Zero after a battle | Subtitles are back in the costume scenes |
| ![Haseo in the costume list](images/haseo.jpg) | ![BoA's costume (needs V's mod)](images/boa.jpg) |
| Haseo in the costume list | BoA's costume (needs V's mod) |

## What the patch adds

**Costumes**
- Up to 12 **new titles, each with its costume** (11 DLC, see [the table](#supported-dlc)). No existing title or costume is replaced.
- The costumes move as they did on PS3: the skeleton, the way the outfit follows the body and the **original physics** (capes, skirts, hair) come straight from the DLC, nothing is redone by hand. Only the BoA costume lacks its original physics.
- **Once in game, you have to add the titles yourself** from the DLC section, like any other DLC. They then count in the title and costume lists.

**Music**
- Haseo and the three idol costumes come **with their own battle and victory themes**, taken from the same PS3 DLC as the costume: nothing else is needed. They play as soon as the costume is worn, at the same loudness as the game's own songs.
- Bonus: these battle songs can also be picked in the **Battle Music Playlist** in Options, without wearing the costume. That menu only exists if you own the *Battle BGM Pack*, which comes with the Deluxe Edition or the [Deluxe Upgrade Pack](https://store.steampowered.com/app/3036400/) on Steam. Five songs are added to it: *Normal Battle* and *Howling Death* (.hack//Link), *Precog*, *Dazzling World* and *ALIVE* (Dearly Stars).
- To hear a costume's own theme, keep Battle Music Settings on its first choice: when the playlist is active, the game gives it priority. The Code Geass, Miku, Toro and BoA costumes never had a theme of their own.

**Victory scenes**
- The special scenes tied to these costumes are still in the remaster (animation and Japanese voices) but had no subtitles. They get them back:

| Scene | Costumes needed |
|---|---|
| Asbel | Suzaku |
| Asbel and Malik | Haseo |
| Cheria and Richard | Kallen |
| Richard | Zero |
| Sophie | C.C. |
| Sophie (sings, shown as ♪) | Miku, Miku's Clothes |
| Pascal | Toro |
| Sophie, Cheria, Pascal and Richard: the Barona party | the three idols |
| Sophie, Cheria, Pascal and Asbel: "We are?!" | the three idols |

**Languages**
- Titles, descriptions and subtitles exist in the **ten languages of the game**: Japanese, English, German, French, Spanish, Italian, Russian, Korean, Traditional and Simplified Chinese.
- Japanese uses the PS3 texts and the lines heard in the voices (except for BoA). The others were **translated with the help of Claude (AI)**, reusing the names and terms of the official translation. Corrections are welcome.

**Fix**
- Works around a crash of the game on exit.

**Not checked in game yet**: the subtitles of the victory scenes that include Sophie or Pascal (Sophie as C.C. or Miku, Pascal as Toro, and the two group scenes with the three idols), and languages other than French.

> **This repository contains no game data.** No models, textures, music or DLC files are included, and requests for them will be closed. You need the Steam game and your own PS3 DLC.

## Supported DLC

| Character | Costume | PS3 file (Japanese version) | Extra |
|---|---|---|---|
| Asbel | Suzaku Kururugi | contents038 | |
| Asbel | .hack//Haseo | contents018 | battle themes |
| Sophie | C.C. | contents039 | |
| Sophie | Hatsune Miku, Miku's Clothes | contents042 | two titles |
| Sophie | Idolmaster Eri | contents015 | battle themes |
| Cheria | Kallen Kozuki | contents040 | |
| Cheria | Idolmaster Ryo | contents016 | battle themes |
| Cheria | Songstress (BoA) | none: Wii only | needs V's mod, no original physics |
| Pascal | Toro | contents043 | |
| Pascal | Idolmaster Ai | contents017 | battle themes |
| Richard | Zero | contents041 | |

DLC are recognised by their content, so the file number does not matter. The other PS3 costumes already ship with the Steam version.

## How to use

1. Back up your saves (`%LOCALAPPDATA%\BANDAI NAMCO Entertainment\Tales of Graces f Remastered\Saved`) and close the game.
2. Dump and **decrypt** your PS3 DLC. You need the `contentsNNNB` and `contentsNNND` files (`.edat` or `.dat`), in a folder or a zip. This tool does not decrypt anything.
3. Download `RestoredCostumesPatcher.exe` from the [Releases](../../releases) page and run it. It finds the Steam game, asks for your DLC folder and shows what it found.
4. Start the game, load your save, open the **Items** menu and go to the last tab (antenna icon): this is the **DLC section**. Choose each new costume and press **Use** to add its title: they are not added automatically.

   ![The DLC section of the Items menu](images/dlc.jpg)

5. Equip the title and level it up to unlock its costume, then wear it.

The mod loader ([BepInEx](https://github.com/BepInEx/BepInEx) 5.4.23.2) is downloaded from its official release if it is not installed yet, and its checksum is verified.

**Sharper textures (optional).** Costume textures are the PS3 originals by default. If you have the *Wii_PS3 DLC Ports* mod by **V** ([voeu.neocities.org](https://voeu.neocities.org/mods/graces)), give its zip to the patcher to use its upscaled textures and to add the BoA costume.

### Command line

    pip install -r requirements.txt
    python -m graces_costumes --game "C:\...\Tales of Graces f Remastered" --dlc "D:\my dlc" [--hd "V mod.zip"] [--list] [--only asbel_suzaku]

### Uninstall

Equip another title on every character and save first, then run the patcher with `--uninstall` or delete `BepInEx/plugins/RestoredCostumes`. Keep a backup: a save made with added titles has not been tested without the mod.

## Good to know

- The plugin only declares the slots it adds. **It does not unlock any paid Steam DLC.**
- It checks the game version at start-up and disables itself if it does not recognise it, for example after an update.
- The gloss maps of the Miku costumes have no equivalent in the remaster and are ignored.
- Problems: open an issue with `BepInEx/LogOutput.log`. Never attach game files.

## Credits

- **eArmada8** – [gracesf_model_tool](https://github.com/eArmada8/gracesf_model_tool), the reference for the PS3 model format
- **V** – [voeu.neocities.org](https://voeu.neocities.org/mods/graces) – the original costume ports, optional source for HD textures and the BoA costume
- [BepInEx](https://github.com/BepInEx/BepInEx), [Harmony](https://github.com/pardeike/Harmony), [UnityPy](https://github.com/K0lb3/UnityPy), [FFmpeg](https://ffmpeg.org)
- Code and translations made with the help of Claude (Anthropic)

Licensed under GPL-3.0. Unofficial fan project, not affiliated with Bandai Namco Entertainment or the owners of the licences featured in the DLC.

---

## Français

Remet dans **Tales of Graces f Remastered (Steam)** les costumes DLC PS3 qui en ont été retirés, **à partir de ta propre copie des DLC PS3**.

- **Aucun fichier d'origine du jeu n'est modifié** : tout se trouve dans `BepInEx/plugins/RestoredCostumes`.
- Seuls les DLC trouvés dans ta copie sont fabriqués : si tu en as deux, tu en auras deux.

| ![Haseo, Kallen et Zero après un combat](images/group.jpg) | ![Les scènes des costumes ont retrouvé leurs sous-titres](images/subtitles.jpg) |
|:---:|:---:|
| Haseo, Kallen et Zero après un combat | Les scènes des costumes ont retrouvé leurs sous-titres |
| ![Haseo dans la liste des costumes](images/haseo.jpg) | ![La tenue de BoA (il faut le mod de V)](images/boa.jpg) |
| Haseo dans la liste des costumes | La tenue de BoA (il faut le mod de V) |

### Ce que le patch ajoute

**Costumes**
- Jusqu'à 12 **nouveaux titres, chacun avec son costume** (11 DLC, voir [le tableau](#dlc-pris-en-charge)). Aucun titre ni costume existant n'est remplacé.
- Les tenues bougent comme sur PS3 : le squelette, la façon dont la tenue suit le corps et la **physique d'origine** (capes, jupes, cheveux) viennent directement des DLC, rien n'est refait à la main. Seule la tenue BoA n'a pas sa physique d'origine.
- **Une fois en jeu, il faut ajouter les titres toi-même** dans la section DLC, comme pour les autres DLC. Ils comptent ensuite dans les listes de titres et de costumes.

**Musiques**
- Haseo et les trois tenues d'idoles viennent **avec leurs musiques de combat et de victoire**, tirées du même DLC PS3 que le costume : il ne faut rien d'autre. Elles se lancent dès que la tenue est portée, au même volume que celles du jeu.
- En bonus, ces musiques de combat peuvent aussi être choisies dans la **liste de lecture** des Options, sans porter la tenue. Ce menu n'existe que si tu as le *Battle BGM Pack*, inclus dans l'édition Deluxe ou dans le [Deluxe Upgrade Pack](https://store.steampowered.com/app/3036400/) sur Steam. Cinq morceaux y sont ajoutés : *Combat normal* et *Howling Death* (.hack//Link), *Precog*, *Dazzling World* et *ALIVE* (Dearly Stars).
- Pour entendre la musique d'une tenue, laisse le réglage de la musique de combat sur son premier choix : si la liste de lecture est active, le jeu la fait passer avant. Les tenues Code Geass, Miku, Toro et BoA n'ont jamais eu de musique à elles.

**Scènes de fin de combat**
- Les scènes spéciales liées à ces tenues sont encore dans le remaster (animation et voix japonaises), mais sans sous-titres. Le patch les leur rend :

| Scène | Tenues à porter |
|---|---|
| Asbel | Suzaku |
| Asbel et Malik | Haseo |
| Cheria et Richard | Kallen |
| Richard | Zero |
| Sophie | C.C. |
| Sophie (elle chante, affiché ♪) | Miku, Habits de Miku |
| Pascal | Toro |
| Sophie, Cheria, Pascal et Richard : la fête de Barona | les trois idoles |
| Sophie, Cheria, Pascal et Asbel : « Nous sommes ?! » | les trois idoles |

**Langues**
- Titres, descriptions et sous-titres existent dans les **dix langues du jeu** : japonais, anglais, allemand, français, espagnol, italien, russe, coréen, chinois traditionnel et simplifié.
- Le japonais reprend les textes de la PS3 et ce que disent les voix (sauf pour BoA). Le reste a été **traduit avec l'aide de Claude (IA)**, avec les noms et termes officiels du jeu. Les corrections sont les bienvenues.

**Correction**
- Évite un plantage du jeu à la fermeture.

**Pas encore vérifié en jeu** : les sous-titres des scènes de fin de combat où Sophie ou Pascal apparaît (Sophie en C.C. ou en Miku, Pascal en Toro, et les deux scènes de groupe avec les trois idoles), et les langues autres que le français.

> **Ce dépôt ne contient aucune donnée du jeu** : ni modèle, ni texture, ni musique, ni DLC. Les demandes de ce genre seront fermées. Il te faut le jeu Steam et tes propres DLC PS3.

### DLC pris en charge

| Personnage | Costume | Fichier PS3 (version japonaise) | En plus |
|---|---|---|---|
| Asbel | Suzaku Kururugi | contents038 | |
| Asbel | .hack//Haseo | contents018 | musiques de combat |
| Sophie | C.C. | contents039 | |
| Sophie | Hatsune Miku, Habits de Miku | contents042 | deux titres |
| Sophie | Idolmaster Eri | contents015 | musiques de combat |
| Cheria | Kallen Kozuki | contents040 | |
| Cheria | Idolmaster Ryo | contents016 | musiques de combat |
| Cheria | Chanteuse (BoA) | aucun : Wii seulement | il faut le mod de V, sans la physique d'origine |
| Pascal | Toro | contents043 | |
| Pascal | Idolmaster Ai | contents017 | musiques de combat |
| Richard | Zero | contents041 | |

Les DLC sont reconnus à leur contenu : le numéro du fichier n'a pas d'importance. Les autres costumes PS3 sont déjà inclus dans la version Steam.

### Utilisation

1. Sauvegarde tes parties (`%LOCALAPPDATA%\BANDAI NAMCO Entertainment\Tales of Graces f Remastered\Saved`) et ferme le jeu.
2. Extrais et **déchiffre** tes DLC PS3. Il faut les fichiers `contentsNNNB` et `contentsNNND` (`.edat` ou `.dat`), dans un dossier ou un zip. L'outil ne déchiffre rien.
3. Télécharge `RestoredCostumesPatcher.exe` sur la page [Releases](../../releases) et lance-le. Il trouve le jeu Steam, demande ton dossier de DLC et affiche ce qu'il a reconnu.
4. Lance le jeu, charge ta partie, ouvre le menu **Objets** et va sur le dernier onglet (l'icône d'antenne) : c'est la **section DLC**. Choisis chaque nouvelle tenue et appuie sur **Utiliser** pour ajouter son titre : ils ne s'ajoutent pas tout seuls.

   ![La section DLC du menu Objets](images/dlc.jpg)

5. Équipe le titre et monte-le en niveau pour débloquer son costume, puis mets-le.

Le chargeur de mods ([BepInEx](https://github.com/BepInEx/BepInEx) 5.4.23.2) est téléchargé depuis sa page officielle s'il n'est pas encore installé, et le fichier est vérifié.

**Textures plus nettes (facultatif).** Par défaut, les textures des costumes sont celles de la PS3. Si tu as le mod *Wii_PS3 DLC Ports* de **V** ([voeu.neocities.org](https://voeu.neocities.org/mods/graces)), donne son zip au patcheur pour utiliser ses textures améliorées et ajouter la tenue BoA.

#### Ligne de commande

    pip install -r requirements.txt
    python -m graces_costumes --game "C:\...\Tales of Graces f Remastered" --dlc "D:\mes dlc" [--hd "mod de V.zip"] [--list] [--only asbel_suzaku]

#### Désinstaller

Équipe d'abord un autre titre sur chaque personnage et sauvegarde, puis lance le patcheur avec `--uninstall` ou supprime `BepInEx/plugins/RestoredCostumes`. Garde une copie de ta sauvegarde : une partie faite avec les titres ajoutés n'a pas été testée sans le mod.

### Bon à savoir

- Le module ne déclare que les emplacements qu'il ajoute. **Il ne débloque aucun DLC payant de Steam.**
- Il vérifie la version du jeu au démarrage et se désactive s'il ne la reconnaît pas, par exemple après une mise à jour.
- Les textures de brillance des costumes de Miku n'ont pas d'équivalent dans le remaster et sont ignorées.
- Un problème ? Ouvre une issue avec le fichier `BepInEx/LogOutput.log`. Ne joins jamais de fichiers du jeu.

### Crédits

- **eArmada8** – [gracesf_model_tool](https://github.com/eArmada8/gracesf_model_tool), la référence pour le format des modèles PS3
- **V** – [voeu.neocities.org](https://voeu.neocities.org/mods/graces) – les portages de costumes d'origine, source facultative des textures HD et de la tenue BoA
- [BepInEx](https://github.com/BepInEx/BepInEx), [Harmony](https://github.com/pardeike/Harmony), [UnityPy](https://github.com/K0lb3/UnityPy), [FFmpeg](https://ffmpeg.org)
- Code et traductions faits avec l'aide de Claude (Anthropic)

Sous licence GPL-3.0. Projet de fan non officiel, sans lien avec Bandai Namco Entertainment ni avec les détenteurs des licences présentes dans les DLC.
