import sys
from PIL import Image
O = sys.argv[1]
a = Image.open(O + '/03_模型/tex/bake_2048.png').convert('RGB').resize((512, 512)); b = Image.open(O + '/03_模型/tex/kr2_Color.png').convert('RGB')
g = Image.open('C:/x3-project/client/Assets/Res/Unit/Role/OutsourcingRes/Gem/Gem_texture.png').convert('RGB')
s = Image.new('RGB', (1536, 512)); s.paste(a, (0, 0)); s.paste(b, (512, 0)); s.paste(g, (1024, 0)); s.save(O + '/06_检查/_贴图_重展UV烘焙_vs_平涂512_vs_Gem.jpg', quality=90)
