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

# config
configx, configy = 1000, 1000

# funktsioon millega saab lisada väljale soovitud koguse toitu suvalisetele koordinaatidele
def lisa_toitu(kogus):
    for el in range(kogus):
        x = random.randint(0, configx - 5)
        y = random.randint(0, configy - 5)
        toit.append((x, y))

# Iga olendi sammu funktsioon
def samm():
    for organism in organismid:
        organism[0] = max(0, min(configx - 10, organism[0] + random.randint(-5, 5)))
        organism[1] = max(0, min(configy - 10, organism[1] + random.randint(-5, 5)))

# algatame pygame akna
pygame.init()
ekraan = pygame.display.set_mode((configx, configy))
pygame.display.set_caption("evo2")

toit = []
organismid = []

# genereerime algse toidu
lisa_toitu(30)
# genereerime organismide järjendi, kus iga olend on järjend, mis koosned x ja y koordinaatidest
for el in range(20):
    x = random.randint(0, configx - 10)
    y = random.randint(0, configy - 10)
    organismid.append([x, y])

while True:  # Game loop
    eventid = [event.type for event in pygame.event.get()]
    
    # programmis väljumistingimus ehk exit conditon
    if pygame.QUIT in eventid:
        break
    
    ekraan.fill("white")
    
    samm()
    lisa_toitu(1)
    
    # joonistame toidu ja organismid
    for x, y in toit:
        pygame.draw.rect(ekraan, "green", (x, y, 5, 5)) # x, y on koordinaadid ja 5, 5 on dimensioon
    for x, y in organismid:
        pygame.draw.circle(ekraan, "blue", (x + 5, y + 5), 5) # ringil on ainult raadius
        
    # uuendame kaadrit
    pygame.display.update()
    pygame.time.wait(100)

pygame.quit()
