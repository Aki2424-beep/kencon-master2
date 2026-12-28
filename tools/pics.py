# assets/shots の撮影画像を図鑑用 WebP に縮小する
from PIL import Image; import glob,os
os.makedirs('assets/web/pics',exist_ok=True)
for x in glob.glob('assets/shots/*.png'): Image.open(x).convert('RGB').resize((720,480),Image.LANCZOS).save('assets/web/pics/'+os.path.basename(x)[:-4]+'.webp',quality=72,method=6)
