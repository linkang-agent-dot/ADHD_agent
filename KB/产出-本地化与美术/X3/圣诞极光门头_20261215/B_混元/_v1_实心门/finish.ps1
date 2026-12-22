$ErrorActionPreference='Stop'
$d='D:\X3\tmp\xmas26_door_B'
$s=(Resolve-Path '..\力总skill\.agents\skills\x3-model-3d').Path
$env:PYTHONUTF8=1;$env:PYTHONDONTWRITEBYTECODE=1;$env:TEMP=$d;$env:TMP=$d;$b='D:\Tools\Blender\blender.exe';$m="$s\scripts\model3d";$f='C:\x3-project\client\Assets\Res\Furniture';
if ($args[0] -eq 'door'){
 python "$s\scripts\bake\brighten_atlas.py" "$d\bake\Aurora_lit_1024.png" 成品\Furniture_Door_Skin16B.png --target '0.13,0.18,0.31,0.46,0.67,0.91'
 if($LASTEXITCODE){exit 1}
 & $b -b "$d\door.blend" -t 5 --python-exit-code 1 -P fit.py -- export *> "$d\door.log"
 if($LASTEXITCODE){exit 2}
 & $b -b -t 4 --python-exit-code 1 -P "$m\cull_check.py" -- (Resolve-Path 成品\Furniture_Door_Skin16B.fbx).Path "$d\cull" *> "$d\cull.log"
 if($LASTEXITCODE){exit 3}
}else{
 python atlas.py
 if($LASTEXITCODE){exit 4}
 python "$s\scripts\bake\brighten_atlas.py" "$d\atlas.png" 成品\Furniture_Wall_Column_Skin16B.png --target '0.19,0.255,0.355,0.49,0.68,0.91' --allow-darken
 if($LASTEXITCODE){exit 5}
 & $b -b -t 5 --python-exit-code 1 -P modules.py *> "$d\modules.log"
 if($LASTEXITCODE){exit 6}
 & $b -b -t 6 --python-exit-code 1 -P scene.py *> "$d\scene.log"
 if($LASTEXITCODE){exit 7}
 Select-String AUDIT "$d\scene.log"
}
python compare.py
