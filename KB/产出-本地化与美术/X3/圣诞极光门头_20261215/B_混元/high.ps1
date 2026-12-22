$s=(Resolve-Path '..\力总skill\.agents\skills\x3-model-3d').Path
$d='D:\X3\tmp\xmas26_door_B'
$env:PYTHONUTF8=1;$env:PYTHONDONTWRITEBYTECODE=1;$env:TEMP=$d;$env:TMP=$d;$b='D:\Tools\Blender\blender.exe';$m="$s\scripts\model3d";$f='C:\x3-project\client\Assets\Res\Furniture';
$g="$d\HY_Aurora\HY_Aurora.glb"
python "$m\remesh.py" 记录 $d HY_Aurora -v h3d6k --dry-run
& $b -b --python-exit-code 1 -P "$m\render_preview.py" -- $g "$d\high" '0,45,90,135,180,225,270,315' 28 448 *> "$d\preview.log"
if($LASTEXITCODE){exit 1}
python "$m\make_sheet.py" ..\概念\house_0_1254x1254.png "$d\high" 成品\highpoly.jpg 'AURORA   /   HUNYUAN 3.6     +28 deg  /  +50 deg'


