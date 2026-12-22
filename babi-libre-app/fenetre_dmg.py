# disposition de la fenêtre de l’image disque : application à gauche, Applications à droite
import sys
from ds_store import DSStore
with DSStore.open(sys.argv[1],'w+') as d:
    d['.']['bwsp']={'ShowStatusBar':False,'ShowToolbar':False,'ShowPathbar':False,'ShowTabView':False,'ShowSidebar':False,'SidebarWidth':0,'ContainerShowSidebar':False,'PreviewPaneVisibility':False,'WindowBounds':'{{200, 160}, {640, 440}}'}
    d['.']['icvp']={'viewOptionsVersion':1,'backgroundType':1,'backgroundColorRed':.93,'backgroundColorGreen':.88,'backgroundColorBlue':.98,'gridOffsetX':0.0,'gridOffsetY':0.0,'gridSpacing':100.0,'arrangeBy':'none','showIconPreview':True,'showItemInfo':False,'labelOnBottom':True,'textSize':13.0,'iconSize':128.0,'scrollPositionX':0.0,'scrollPositionY':0.0}
    d['.']['vSrn']=('long',1); d['.']['icvl']=('type',b'icnv')
    d['Babi Libre.app']['Iloc']=(165,150); d['Applications']['Iloc']=(475,150); d['À lire avant d’ouvrir.txt']['Iloc']=(320,320)
