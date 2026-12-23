# Tales of Graces f Remastered – Restored Costumes

*[Version française plus bas](#français)*

Brings the PS3 costume DLC that were left out of **Tales of Graces f Remastered (Steam)** back into the game, **built from your own PS3 DLC dump**.

- Costumes are **added as new titles**. No existing costume or title is replaced.
- The original PS3 skeleton, skinning and **cloth/hair physics** are converted, not approximated.
- The original battle themes come back for Haseo and the three idol costumes. In Options, keep Battle Music Settings on its first choice: when the battle playlist is active, the game gives it priority over costume music.
- The victory scenes tied to these costumes are still in the remaster, but without subtitles: they get them back (French, and English for every other language). Home-made translation; the ones with Sophie and Pascal still have to be checked in game.
- Only the DLC found in your dump are built. If you own two of them, you get two.
- **No original game file is modified**: everything lives in `BepInEx/plugins/RestoredCostumes`.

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
4. Start the game and claim the new DLC from the in-game DLC menu, like any other. Equip the title and level it up to unlock the costume.

The mod loader ([BepInEx](https://github.com/BepInEx/BepInEx) 5.4.23.2) is downloaded from its official release if it is not installed yet, and its checksum is verified.

**Sharper textures (optional).** Costume textures are the PS3 originals by default. If you have the *Wii_PS3 DLC Ports* mod by **V** ([voeu.neocities.org](https://voeu.neocities.org)), give its zip to the patcher to use its upscaled textures and to add the BoA costume.

### Command line

    pip install -r requirements.txt
    python -m graces_costumes --game "C:\...\Tales of Graces f Remastered" --dlc "D:\my dlc" [--hd "V mod.zip"] [--list] [--only asbel_suzaku]

### Uninstall

Equip another title on every character and save first, then run the patcher with `--uninstall` or delete `BepInEx/plugins/RestoredCostumes`. Keep a backup: a save made with added titles has not been tested without the mod.

## Good to know

- The plugin only declares the slots it adds. **It does not unlock any paid Steam DLC.**
- It checks the game version at start-up and disables itself if it does not recognise it, for example after an update.
- It also works around a crash of the game on exit.
- The gloss maps of the Miku costumes have no equivalent in the remaster and are ignored.
- Problems: open an issue with `BepInEx/LogOutput.log`. Never attach game files.

## Credits

- **eArmada8** – [gracesf_model_tool](https://github.com/eArmada8/gracesf_model_tool), the reference for the PS3 model format
- **V** – the original costume ports, optional source for HD textures and the BoA costume
- [BepInEx](https://github.com/BepInEx/BepInEx), [Harmony](https://github.com/pardeike/Harmony), [UnityPy](https://github.com/K0lb3/UnityPy), [FFmpeg](https://ffmpeg.org)
- Written with the help of Claude (Anthropic)

Licensed under GPL-3.0. Unofficial fan project, not affiliated with Bandai Namco Entertainment or the owners of the licences featured in the DLC.

---

## Français

Remet dans **Tales of Graces f Remastered (Steam)** les costumes DLC PS3 qui en ont été retirés, **à partir de ta propre copie des DLC PS3**.

- Les costumes sont **ajoutés comme nouveaux titres**. Rien n'est remplacé.
- Le squelette, les poids et la **physique d'origine de la PS3** (capes, jupes, cheveux) sont convertis, pas approximés.
- Les musiques de combat d'origine reviennent pour Haseo et les trois tenues d'idoles. Dans Options, laisse le réglage de la musique de combat sur son premier choix : si la liste de lecture est active, le jeu la fait passer avant la musique des tenues.
- Les scènes de fin de combat propres à ces tenues, encore présentes dans le remaster mais muettes à l'écran, retrouvent des sous-titres (français, anglais pour les autres langues). Traduction maison ; celles de Sophie et Pascal restent à vérifier en jeu.
- Seuls les DLC trouvés dans ta copie sont fabriqués : si tu en as deux, tu en auras deux.
- **Aucun fichier d'origine du jeu n'est modifié.**

> **Ce dépôt ne contient aucune donnée du jeu** : ni modèle, ni texture, ni musique, ni DLC. Il te faut le jeu Steam et tes propres DLC PS3.

### Utilisation

1. Sauvegarde tes parties et ferme le jeu.
2. Extrais et **déchiffre** tes DLC PS3 : il faut les fichiers `contentsNNNB` et `contentsNNND` (`.edat` ou `.dat`), dans un dossier ou un zip. L'outil ne déchiffre rien.
3. Télécharge `RestoredCostumesPatcher.exe` dans les [Releases](../../releases) et lance-le. Il trouve le jeu Steam, demande ton dossier de DLC et affiche ce qu'il a reconnu.
4. Dans le jeu, récupère les nouveaux DLC dans le menu prévu, équipe le titre et monte-le en niveau pour débloquer le costume.

**Textures plus nettes (facultatif)** : si tu as le mod *Wii_PS3 DLC Ports* de **V** ([voeu.neocities.org](https://voeu.neocities.org)), donne son zip au patcheur pour utiliser ses textures HD et ajouter la tenue BoA de Cheria.

**Désinstaller** : équipe d'abord un autre titre sur chaque personnage et sauvegarde, puis supprime `BepInEx/plugins/RestoredCostumes`. Garde une copie de ta sauvegarde : une partie faite avec les titres ajoutés n'a pas été testée sans le mod.

Le module ne déclare que les emplacements qu'il ajoute : **il ne débloque aucun DLC payant de Steam**. Si le jeu est mis à jour et qu'il ne le reconnaît plus, il se désactive tout seul.
