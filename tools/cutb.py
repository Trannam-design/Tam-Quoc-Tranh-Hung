from PIL import Image
im=Image.open('grid.png').convert('RGB')
rows=[(82,215,[(184,386),(393,604),(611,818),(826,1038),(1046,1280)]),
(230,363,[(184,380),(389,588),(595,798),(807,1012),(1021,1280)]),
(379,511,[(184,370),(378,572),(581,781),(790,998),(1006,1280)]),
(528,662,[(182,366),(374,562),(570,763),(772,981),(990,1280)]),
(677,815,[(184,360),(368,559),(567,763),(771,980),(988,1280)])]
keys=['market','irrigation','academy','forge','barracks']
import os; os.makedirs('bl',exist_ok=True)
sheet=Image.new('RGB',(5*210,5*145),(240,230,200))
for r,(y0,y1,cols) in enumerate(rows):
    for c,(x0,x1) in enumerate(cols):
        t=im.crop((x0+8,y0+8,x1-8,y1-8)).resize((200,135),Image.LANCZOS)
        t.save(f'bl/{keys[r]}{c+1}.webp',quality=86)
        sheet.paste(t,(c*210,r*145))
sheet.save('blsheet.png')
