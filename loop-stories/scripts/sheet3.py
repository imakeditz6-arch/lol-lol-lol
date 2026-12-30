import sys
from PIL import Image, ImageDraw
f = sys.argv[3:]; n = int(sys.argv[2]); w = 300; h = 533; R = -(-len(f) // n); S = Image.new('RGB', (w * n, h * R)); d = ImageDraw.Draw(S)
for k, x in enumerate(f): S.paste(Image.open(x).convert('RGB').resize((w, h)), (k % n * w, k // n * h)); d.text((k % n * w + 6, k // n * h + 4), x.split('_')[-1][:-4], fill='red', font_size=26)
S.save(sys.argv[1], quality=88)
