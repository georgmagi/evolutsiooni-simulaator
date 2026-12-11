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
import pygame
import random

# config: akna laius ja kõrgus pikslites
configx, configy = 1000, 1000


class Organism:
    """Üks olend simulatsioonis.

    Praegu on organismil ainult asukoht (x, y). (x, y) on organismi ümbritseva
    10x10 ruudu vasak ülanurk; organismi ring joonistatakse selle ruudu sisse.
    Hiljem saab siia lisada pärilikud omadused (kiirus, nägemisulatus, energia).
    """

    def __init__(self, x, y):
        # __init__ käivitub siis, kui loome uue organismi: Organism(x, y)
        # self tähendab "see konkreetne organism"; self.x on just selle organismi x
        self.x = x
        self.y = y

    def samm(self):
        # Liigume juhuslikult kuni 5 pikslit igas suunas.
        # min(...) ei lase x-il minna üle configx - 10 (ring jääks muidu ekraanist välja),
        # max(0, ...) ei lase x-il minna alla nulli. Sama y-ga.
        self.x = max(0, min(configx - 10, self.x + random.randint(-5, 5)))
        self.y = max(0, min(configy - 10, self.y + random.randint(-5, 5)))

    def joonista(self, ekraan):
        # Ringi keskpunkt on (x + 5, y + 5) ja raadius 5,
        # seega ring täidab ruudu x..x+10, y..y+10
        pygame.draw.circle(ekraan, "blue", (self.x + 5, self.y + 5), 5)


# funktsioon millega saab lisada väljale soovitud koguse toitu suvalistele koordinaatidele.
# Toit on lihtsalt ennik (x, y): tal pole omadusi ega käitumist, seega klassi pole vaja.
def lisa_toitu(kogus):
    for el in range(kogus):
        x = random.randint(0, configx - 5)
        y = random.randint(0, configy - 5)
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
    organismid.append(Organism(x, y))

while True:  # Game loop
    eventid = [event.type for event in pygame.event.get()]

    # programmis väljumistingimus ehk exit condition
    if pygame.QUIT in eventid:
        break

    ekraan.fill("white")

    # iga organism teeb ühe sammu (kutsume välja tema enda meetodi samm)
    for organism in organismid:
        organism.samm()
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
