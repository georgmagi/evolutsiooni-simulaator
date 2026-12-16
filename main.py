"""
Evolutsiooni simulaator
alfa versioona
Autorid: Georg Mathias Mägi, Siim Kängsepp

Kasutasime tehisaru abi idee kohandamisel ja programmeerimis võtete ideede korral.

Meie projekt on 2D evolutsioonisimulaator, kus organismid liiguvad, otsivad toitu ja konkureerivad ellujäämise nimel.
Eesmärk on anda organismidele erinevad pärilikud omadused, näiteks kiirus ja nägemisulatus, mis mõjutavad nende käitumist ja energiakulu.
Organismid saavad paljuneda ning järglased pärivad vanemate omadusi väikeste juhuslike muutustega ehk mutatsioonidega.
Nii saab uurida, kuidas erinevates tingimustes osutuvad erinevad omadused kasulikuks. Äkki on kõige olulisem hoopis kohanemisvõime?
Praeguses alfaversioonis on olemas graafiline maailm, juhuslikult liikuvad organismid ja toidu genereerimine.
Toidu otsimise mehaanika, söömine ning evolutsiooniloogika on edasised arendused.
"""
import ctypes
import math
import pygame
import random
import sys

# Simulatsioon toimub alati 1920x1080 "maailmaühikutes", ükskõik mis monitoril.
# Joonistamisel korrutame kõik koordinaadid ja suurused skaalaga, nii et pilt
# on igal monitoril terav (4K-l 2x suurem, 1080p-l 1x) ja simulatsioon ise identne.
LAIUS, KÕRGUS = 1920, 1080
PANEELI_LAIUS = 400                      # parempoolse infopaneeli laius
configx = LAIUS - PANEELI_LAIUS  # maailma laius
configy = KÕRGUS                 # maailma kõrgus
MAAILMA_ALGUS = PANEELI_LAIUS    # paneel on vasakul, maailm algab ekraanil paneeli järel

pygame.init()
ekraan = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)  # igal monitoril fullscreen
pygame.display.set_caption("evolutsioon")
skaala = ekraan.get_height() / KÕRGUS  # mitu ekraanipikslit on üks maailmaühik
font = pygame.font.SysFont(None, int(24 * skaala))  # font.render teeb tekstist pildi ja blit kleebib selle ekraanile, none on vaikimisi font

KIIRUS_PUNKTI_KOHTA = 0.1 
NÄGEMINE_PUNKTI_KOHTA = 2.0
ENERGIA_KULU_SAMMU_KOHTA = 0.3


class Organism:

    def __init__(self, x, y, suund, energia, geenid): # konstruktor
        self.x = x
        self.y = y
        self.geenid = geenid
        summa = sum(geenid.values())
        self.evolutsiooni_punktid = random.gauss(100, 10) # normaaljaotus - õnnefaktor
        self.kiirus = geenid["kiirus"] / summa * self.evolutsiooni_punktid * KIIRUS_PUNKTI_KOHTA
        self.nägemisulatus = geenid["nägemisulatus"] / summa * self.evolutsiooni_punktid * NÄGEMINE_PUNKTI_KOHTA
        self.suund = suund 
        self.energia = energia
        
    
    def samm(self, toit):
        # 1) Otsime lähima toidu, mida organism näeb.
        #    lähim_toit jääb None-iks, kui ühtegi toitu pole nägemisulatuses.
        lähim_toit = None
        lähim_kaugus = self.nägemisulatus  # kaugemal olevaid toite ei näe
        for toit_x, toit_y in toit:
            # kaugus organismist toiduni (Pythagorase teoreem: sqrt(x² + y²))
            kaugus = math.hypot(toit_x - self.x, toit_y - self.y)
            if kaugus <= lähim_kaugus:
                lähim_kaugus = kaugus
                lähim_toit = (toit_x, toit_y)

        if lähim_toit is not None:
            # 2a) Nägi toitu: liigume selle poole otse, sirgjoones.
            toit_x, toit_y = lähim_toit
            x1 = toit_x - self.x
            y1 = toit_y - self.y
            if lähim_kaugus <= self.kiirus:
                # Toit on nii lähedal, et jõuame ühe sammuga kohale.
                # (Muidu astuksime üle ja hakkaksime edasi-tagasi võnkuma.)
                self.x = toit_x
                self.y = toit_y
                toit.remove(lähim_toit)
                self.energia += 10
            else:
                # x1 / kaugus ja y1 / kaugus on suund pikkusega 1
                # korrutame kiirusega, et samm oleks täpselt self.kiirus pikslit pikk.
                self.x += x1 / lähim_kaugus * self.kiirus
                self.y += y1 / lähim_kaugus * self.kiirus
        else:
            # 2b) Ei näinud midagi: ekleme ringi. Astume self.kiirus pikslit suunas self.suund
            #     ja pöörame suunda veidi juhuslikult, nii et liikumine on sujuv.
            self.x += self.kiirus * math.cos(self.suund)
            self.y += self.kiirus * math.sin(self.suund)
            
            self.suund += random.uniform(-math.pi / 8, math.pi / 8) # suuna muutus piiritletud nurgana, et uitamine poleks liiga jittery

        # 3) Seinad: kõigepealt peegeldame suuna, siis surume organismi ekraani sisse tagasi.
        #min(...) ei lase üle configx - 10, max(0, ...) ei lase alla nulli.
        if self.x > configx - 10 or self.x < 0:
            self.suund = math.pi - self.suund    #vasak/parem sein: x-liikumine muutub vastupidiseks
        if self.y > configy - 10 or self.y < 0:
            self.suund = -self.suund             # ülemine/alumine sein: y-liikumine muutub vastupidiseks
        self.x = max(0, min(configx - 10, self.x))
        self.y = max(0, min(configy - 10, self.y))

        self.energia -= ENERGIA_KULU_SAMMU_KOHTA 

    def joonista(self, pind):
        # Ringi keskpunkt on (x + 5, y + 5) ja raadius 5 maailmaühikut,
        # seega ring täidab ruudu x..x+10, y..y+10. Ekraanil korrutame skaalaga.
        pygame.draw.circle(pind, "blue", ((MAAILMA_ALGUS + self.x + 5) * skaala, (self.y + 5) * skaala), 5 * skaala)


    def paljune(self):
        self.energia /= 2 # paljuneja annab pool oma energiat ära
        järglase_geenid = {}
        for nimi, kaal in self.geenid.items():
            uus_kaal = kaal * math.exp(random.gauss(0, 0.1)) # e^x tagastab alati positiivse väärtuse ja korrutades pole kaalude triivimine probleem,
            järglase_geenid[nimi] = uus_kaal                 # normaaljaotus on ümber väärtuse 0 standardhälvega 0.1, nii et enamasti on muutus väike
        järglase_suund = self.suund + random.uniform(-math.pi/2, math.pi/2)
        järglase_energia = self.energia
        return Organism(self.x, self.y, järglase_suund, järglase_energia, järglase_geenid)


# funktsioon millega saab lisada väljale soovitud koguse toitu suvalistele koordinaatidele.
# Toit on lihtsalt ennik (x, y): tal pole omadusi ega käitumist, seega klassi pole vaja.
def lisa_toitu(kogus):
    for _ in range(kogus):
        x = random.randint(0, configx - 10)
        y = random.randint(0, configy - 10)
        toit.append((x, y))

toit = []
organismid = [] # organismide objektide järjend

ajalugu = []
kaader = 0

def mõõda(kaader, organismid):
    populatsioon = len(organismid)
    osakaalud = {}
    for organism in organismid:
        kaalude_summa = sum(organism.geenid.values())

        for nimi, kaal in organism.geenid.items():
            osakaalud[nimi] = osakaalud.get(nimi, 0) + kaal / kaalude_summa
    for nimi in osakaalud:
        osakaalud[nimi] /= populatsioon # kõikide organismide kaalude keskmine

    return {"kaader": kaader, "populatsioon": populatsioon, "osakaalud": osakaalud}

ÄÄR = 20  # tühi ruum paneeli servas

def joonista_joon(pind, väärtused, max_väärtus, ülemine, kõrgus, värv):
    if len(väärtused) < 2:  # joone jaoks on vaja vähemalt 2 punkti
        return
    laius = PANEELI_LAIUS - 2 * ÄÄR
    punktid = []
    for i, väärtus in enumerate(väärtused):
        x = ÄÄR + i / (len(väärtused) - 1) * laius           # kogu ajalugu mahub paneeli laiusesse
        y = ülemine + kõrgus - väärtus / max_väärtus * kõrgus  # suurem väärtus = kõrgemal
        punktid.append((x * skaala, y * skaala))
    pygame.draw.lines(pind, värv, False, punktid, max(1, int(2 * skaala))) #joon paksus vähemalt 1 piksel, skaleeritud

def joonista_graafikud(pind, ajalugu):
    populatsioonid = [mõõt["populatsioon"] for mõõt in ajalugu]
    suurim = max(populatsioonid, default=1) or 1
    kirjuta(pind, f"populatsioon: {populatsioonid[-1] if populatsioonid else 0}", ÄÄR, 15)
    joonista_joon(pind, populatsioonid, suurim, 40, 300, "blue")

    nimed = []
    for mõõt in ajalugu:
        for nimi in mõõt["osakaalud"]:
            if nimi not in nimed:
                nimed.append(nimi)

    kirjuta(pind, "geenide keskmine osakaal", ÄÄR, 375)
    for i, nimi in enumerate(nimed):
        värv = GRAAFIKU_VÄRVID[i % len(GRAAFIKU_VÄRVID)]
        väärtused = [mõõt["osakaalud"].get(nimi, 0) for mõõt in ajalugu]
        joonista_joon(pind, väärtused, 1, 400, 150, värv)
        kirjuta(pind, f"{nimi}: {väärtused[-1]:.2f}", ÄÄR, 400 + i * 25, värv)  # legend graafiku all

def kirjuta(pind, tekst, x, y, värv="black"):
    pilt = font.render(tekst, True, värv)  # True = siledad servad
    pind.blit(pilt, (x * skaala, y * skaala))

# genereerime 20 organismi juhuslikesse kohtadesse
for el in range(20):
    x = random.randint(0, configx - 10)
    y = random.randint(0, configy - 10)
    suund = random.uniform(0, 2 * math.pi)  # igal organismil on alguses juhuslik suund 0-2π
    energia = random.randint(90, 100)
    geenid = {"kiirus": random.uniform(0.2, 0.8), "nägemisulatus": random.uniform(0.2, 0.8)} #loosime igale organismile algsed geenid.
    organismid.append(Organism(x, y, suund, energia, geenid))


GRAAFIKU_VÄRVID = ["red", "orange", "purple", "brown", "black"]

# genereerime algse toidu
lisa_toitu(30)

pause = False

while True:  # Game loop
    eventid = pygame.event.get()
    
    # väljumine: akna sulgemine või ESC-klahv
    if any(e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE) for e in eventid):
        break
    for e in eventid:
        if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
            pause = not pause

    ekraan.fill("white")
    pygame.draw.rect(ekraan, (235, 235, 235), (0, 0, PANEELI_LAIUS * skaala, KÕRGUS * skaala))  # paneeli taust vasakul
    joonista_graafikud(ekraan, ajalugu)

    # iga organism teeb ühe sammu (kutsume välja tema enda meetodi samm)
    elus_organismid = []
    for organism in organismid:
        organism.samm(toit)

        if organism.energia > 0:
            elus_organismid.append(organism) # siin on parem lugeda elus organisme, kes jatkavad eksisteerimist kui otsida neid kes lakkavad

        if organism.energia > 120:
            elus_organismid.append(organism.paljune()) # kui organismi energia kasvad üle 120 siis ta paljuneb

    organismid = elus_organismid.copy() # kõik kelle energi oli suurem kui 0 salvestatakse abijärjendist nö main järjendisse

    lisa_toitu(1)

    # joonistame toidu ja organismid
    for x, y in toit:
        pygame.draw.rect(ekraan, "green", ((MAAILMA_ALGUS + x) * skaala, y * skaala, 5 * skaala, 5 * skaala))  # 5x5 ruut, nihutatud paneeli võrra ja skaleeritud
    for organism in organismid:
        organism.joonista(ekraan)

    if kaader % 10 == 0: # igas kümnes kaader mõõdame seisu ja salvestame selle ajalukkku
        ajalugu.append(mõõda(kaader, organismid))

    # uuendame kaadrit
    pygame.display.update() # uuendame kaadrit
    pygame.time.wait(1) # 10 kaadrit sekundis

    kaader += 1

pygame.quit()
