"""Choose installed script coverage for original multilingual asset names."""
from functools import lru_cache
from PIL import ImageFont
@lru_cache(maxsize=12)
def _font(name,size):return ImageFont.truetype('C:/Windows/Fonts/'+name,size)
def contact_font(text,size):
    if any(0x590<=ord(c)<=0x8FF or 0xFB50<=ord(c)<=0xFEFF for c in text):name='arial.ttf'
    elif any(0xAC00<=ord(c)<=0xD7AF for c in text):name='malgun.ttf'
    else:name='msyh.ttc'
    return _font(name,size)
