import sys; sys.path.insert(0,'../../tools')
import card
D='03.12.2026'
specs={
 'p2_movlaev.jpg':dict(bg='bg/steppe.jpg',kind='title',title='MOVLAEV',sub='под угрозой выдачи',line='Мансур Мовлаев: карцер в Алматы',date=D),
 'p1_utro.jpg':dict(bg='bg/tower.jpg',kind='title',title='SIY',sub='слово дня',line='Siy — честь, достоинство',date=D,shift=(0.06,0)),
 'p4_kica.jpg':dict(bg='bg/village.jpg',kind='kica',kica='Ẋeq̇al dolçu stagana cẋa doş töar du.',size=76,ru='Умному человеку хватит одного слова.',date=D),
}
for out,a in specs.items():
    card.make(a,out); print(out)
