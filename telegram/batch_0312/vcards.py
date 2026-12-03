import sys, subprocess; sys.path.insert(0,'../../tools')
import card
from PIL import Image
D='03.12.2026'
specs={
 'p0_den.mp4':dict(bg='bg/dawn.jpg',kind='day',day='Yeariŋ de du',date=D,
   note='Şi ezar tq̇e yalxalġaçu şeraŋ Ġuraŋ bettaŋ qoalġa de',
   word='SIY',word_ru='честь, достоинство',
   kica='Ẋeq̇al dolçu stagana cẋa doş töar du.',kica_ru='Умному человеку хватит одного слова.'),
 'p3_musaeva_video.mp4':dict(bg='bg/court.jpg',kind='title',title='MUSAEVA',sub='пятый год в заключении',
   line='Кассация оставила приговор Заремы Мусаевой в силе',date=D,shift=(-0.1,0)),
}
FPS,DUR=30,10
for out,a in specs.items():
    ov=Image.new('RGBA',(card.S,card.S),(0,0,0,0))
    card.frame(ov); card.KINDS[a['kind']](ov,a)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1080','-r',str(FPS),'-i','-',
       '-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-preset','medium','-movflags','+faststart',out],stdin=subprocess.PIPE)
    n=FPS*DUR
    for i in range(n):
        t=i/FPS
        im=card.background(a['bg'],1.0+0.08*i/n,tuple(a.get('shift',(0,0))))
        im.alpha_composite(ov)
        im=im.convert('RGB')
        if t<1.0:
            im=Image.blend(Image.new('RGB',im.size),im,t)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); print(out)
    im.save(out.replace('.mp4','_last.jpg'),quality=85)
