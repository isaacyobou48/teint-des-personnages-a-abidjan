import re,sys,os,glob; from num2words import num2words
S=os.environ['BABI_TRAVAIL']+'/'
R=[(r'\bTreichville\b','Trèchville'),(r'\bBK\b(?! 8375)','bé ka'),(r'\bFM\b','eff emme'),(r'BK 8375 CI','bé ka, quatre-vingt-trois soixante-quinze, cé i'),(r'♪|«|»|\*',''),(r'\bF ?CFA\b','francs CFA'),(r'\bMme\b','Madame'),(r'\bMadame Z\.','Madame Zède.'),(r'\bMadame Z\b','Madame Zède'),(r'\bA\. Zadi','A Zadi'),(r'^Z…','Zède…'),(r'(?<=« )Z…','Zède…'),(r'Pfff+…?','Ouf…'),(r'Buuu+t','But'),(r'\bscooters?\b','scouteur'),(r'\bdeal\b','dil'),(r'\bWhatsApp\b','ouatsappe'),(r'\b[Ss]howroom\b','chouroume'),(r'\bhigh-tech\b','aïe-tèque'),(r'\bCash\b','cache'),(r'\bcash\b','cache'),(r'\b[Ww]ax\b','ouaxe'),(r'\bCity\b','citi'),(r'\bC2I\b','cé deux i'),(r'\bdos\b(?!s)','do'),(r'\bInch’Allah\b','inchallah'),(r'\bEbimpé\b','Ébimpé'),(r'\bOK\b','okay')]
def dit(t):
    for a,b in R: t=re.sub(a,b,t)
    t=re.sub(r'(\d)[ \u00a0\u202f](\d{3})\b',r'\1\2',t) if 'BABI' not in t else t
    t=re.sub(r'(\d+) ?h ?(\d+)?\b',lambda m:num2words(int(m[1]),lang='fr')+' heures'+(' '+num2words(int(m[2]),lang='fr') if m[2] else ''),t)
    t=re.sub(r'\d+',lambda m:num2words(int(m[0]),lang='fr'),t)
    t=re.sub(r'\b[A-ZÀÉÈÊÇÔ’]{3,}\b',lambda m:m[0].lower(),t); t=t.replace('?!','?').replace('!?','?').replace(' ,',','); t=re.sub(r'\s+',' ',t).strip(); return t
L={os.path.basename(f)[:-4]:tuple(open(f,encoding='utf8').read().split('\t')) for f in sorted(glob.glob(S+'son/vx/*.txt'))}
if __name__=='__main__':
    for k,(v,t) in L.items():
        d=dit(t)
        if re.search(r'\d',t) or re.search(r'[A-Z]{2,}',t): print(v,'|',t,'→',d)
