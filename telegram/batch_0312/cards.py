import sys; sys.path.insert(0,'../../tools')
import card
D='03.12.2026'
specs={
 'p2_movlaev.jpg':dict(bg='bg/steppe.jpg',kind='title',title='MOVLAEV',sub='под угрозой выдачи',line='Мансур Мовлаев: карцер в Алматы',date=D),
}
for out,a in specs.items():
    card.make(a,out); print(out)
