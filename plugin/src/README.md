# Building the plugin

`../RestoredCostumes.dll` is built from `Plugin.cs`, `Track.cs`, `Subtitles.cs`, `Playlist.cs` and `Texts.cs` as a .NET Framework library (C# latest). References, all taken from your own
installation: `BepInEx.dll` and `0Harmony.dll` (BepInEx/core), and from `Tales of Graces f Remastered_Data/Managed`:
`Assembly-CSharp.dll`, `CriMw.CriWare.Runtime.dll`, `Unity.Addressables.dll`, `Unity.ResourceManager.dll`, the `UnityEngine*.dll`
modules, `mscorlib.dll`, `netstandard.dll`, `System*.dll`.

`hook.c` is the source of the small path-redirection routine embedded (base64) in `Plugin.cs`:

    gcc -O2 -fno-stack-protector -fno-asynchronous-unwind-tables -fno-tree-vectorize -fno-tree-loop-distribute-patterns \
        -mno-sse -mno-red-zone -ffreestanding -fno-jump-tables -fcf-protection=none -c hook.c
    objcopy -O binary -j .text.start hook.o hook.bin
