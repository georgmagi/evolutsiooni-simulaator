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
import math
import pygame
import random

# config: akna laius ja kõrgus pikslites
configx, configy = 1000, 1000


class Organism:
    """Üks olend simulatsioonis.

    Organismil on asukoht (x, y), kiirus ja nägemisulatus. (x, y) on organismi ümbritseva
    10x10 ruudu vasak ülanurk; organismi ring joonistatakse selle ruudu sisse.
    Kiirus on suurim pikslite arv, mille võrra organism ühe sammuga liigub.
    Nägemisulatus on kaugus pikslites, kust organism toitu märkab.
    Hiljem saab siia lisada teisi pärilikke omadusi (energia).
    """

    def __init__(self, x, y, kiirus, nägemisulatus, suund, energia):
        # __init__ käivitub siis, kui loome uue organismi: Organism(x, y, kiirus)
        # self tähendab "see konkreetne organism"; self.x on just selle organismi x
        self.x = x
        self.y = y
        self.kiirus = kiirus
        self.nägemisulatus = nägemisulatus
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

        self.energia -= self.kiirus/100 + self.nägemisulatus/200

    def joonista(self, ekraan):
        # Ringi keskpunkt on (x + 5, y + 5) ja raadius 5,
        # seega ring täidab ruudu x..x+10, y..y+10
        pygame.draw.circle(ekraan, "blue", (self.x + 5, self.y + 5), 5)


# funktsioon millega saab lisada väljale soovitud koguse toitu suvalistele koordinaatidele.
# Toit on lihtsalt ennik (x, y): tal pole omadusi ega käitumist, seega klassi pole vaja.
def lisa_toitu(kogus):
    for el in range(kogus):
        x = random.randint(0, configx - 10)
        y = random.randint(0, configy - 10)
        toit.append((x, y))


# algatame pygame akna
pygame.init()
ekraan = pygame.display.set_mode((configx, configy))
pygame.display.set_caption("evo2")

toit = []
organismid = []  # järjend Organism-objektidest

# genereerime algse toidu
lisa_toitu(30)
# genereerime 20 organismi juhuslikesse kohtadesse
for el in range(20):
    x = random.randint(0, configx - 10)
    y = random.randint(0, configy - 10)
    kiirus = random.randint(1, 5)  # igal organismil on alguses juhuslik kiirus 1-5
    nägemisulatus = random.randint(30, 150)  # igal organismil on alguses juhuslik nägemisulatus 30-150
    suund = random.uniform(0, 2 * math.pi)  # igal organismil on alguses juhuslik suund 0-2π
    energia = random.randint(90, 100)
    organismid.append(Organism(x, y, kiirus, nägemisulatus, suund, energia))

while True:  # Game loop
    eventid = [event.type for event in pygame.event.get()]

    # programmis väljumistingimus ehk exit condition
    if pygame.QUIT in eventid:
        break

    ekraan.fill("white")

    # iga organism teeb ühe sammu (kutsume välja tema enda meetodi samm)
    elus_organismid = []
    for organism in organismid:
        organism.samm(toit)

        if organism.energia > 0:
            elus_organismid.append(organism)
    organismid = elus_organismid.copy()
    lisa_toitu(1)

    # joonistame toidu ja organismid
    for x, y in toit:
        pygame.draw.rect(ekraan, "green", (x, y, 5, 5))  # x, y on koordinaadid ja 5, 5 on dimensioon
    for organism in organismid:
        organism.joonista(ekraan)

    # uuendame kaadrit
    pygame.display.update()
    pygame.time.wait(100)

pygame.quit()
