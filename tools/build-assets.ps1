# Rebuilds every generated asset from the scripts in tools/blender. The light bake takes several minutes.
$b = "$PSScriptRoot\blender"; $run = "$b\run.ps1"
powershell -ExecutionPolicy Bypass -File $run "$b\textures.py"
foreach ($f in 'human','monster') { powershell -ExecutionPolicy Bypass -File $run "$b\santa.py" $f }
foreach ($e in 'marnie','pip','tobias','taken','you','player') { powershell -ExecutionPolicy Bypass -File $run "$b\elf.py" $e }
powershell -ExecutionPolicy Bypass -File $run "$b\factory.py" bake 2048 40
powershell -ExecutionPolicy Bypass -File $run "$b\pack.py" 96
foreach ($a in 'stores','works','basement','office','yard','home') { powershell -ExecutionPolicy Bypass -File $run "$b\$a.py" bake 2048 32; powershell -ExecutionPolicy Bypass -File $run "$b\pack.py" 96 $a }
powershell -ExecutionPolicy Bypass -File $run "$b\nutcracker.py"
powershell -ExecutionPolicy Bypass -File $run "$b\prototype.py"
powershell -ExecutionPolicy Bypass -File $run "$b\forgotten.py"
