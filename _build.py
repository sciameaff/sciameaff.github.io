# -*- coding: utf-8 -*-
"""Generatore del sito Bussola Acquisti (v2). Uso: python3 _build.py
Legge _articoli.json (+ _extra.json opzionale) e scrive tutte le pagine HTML, sitemap.xml, robots.txt e cerca.json."""
import json, html, re, os, datetime
SITE = "Bussola Acquisti"; URL = "https://bussolaacquisti.it"; TG = "https://t.me/bussolaacquisti"; PIN = "https://it.pinterest.com/bussolaacquisti/"
OGGI = datetime.date.today()
MESI = ["gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"]
DATE = f"{OGGI.day} {MESI[OGGI.month-1]} {OGGI.year}"
SEZ = {
 "cucina": ("Cucina", "Robot, impastatrici, macchine da caffè e piccoli elettrodomestici: cosa conta davvero prima di comprare.", "#d9603b", "#fff1ea"),
 "pulizia": ("Pulizia di casa", "Robot aspirapolvere, vapore, lavapavimenti e purificatori: come scegliere senza farsi confondere dalle sigle.", "#2f7bc4", "#eaf3fc"),
 "casa-smart": ("Casa smart", "Videocamere, prese, termostati e serrature intelligenti: comodità, sicurezza e privacy spiegate semplici.", "#2e9e6a", "#e8f6ef"),
}
E = lambda s: html.escape(str(s or ""), quote=True)
def words(h): return len(re.sub(r"<[^>]+>", " ", h).split())

# ---------- illustrazioni SVG ----------
def illu(sez, size=220):
    c = SEZ.get(sez, SEZ["cucina"])[2]
    if sez == "cucina":
        body = f'''<ellipse cx="110" cy="182" rx="70" ry="10" fill="#0003"/><rect x="58" y="58" width="104" height="22" rx="11" fill="#163a5f"/><path d="M70 80h80l-10 52H80z" fill="#fff"/><path d="M80 132h60v18a12 12 0 0 1-12 12H92a12 12 0 0 1-12-12z" fill="#163a5f"/><rect x="66" y="160" width="88" height="22" rx="8" fill="{c}"/><circle cx="110" cy="171" r="5" fill="#fff"/><path d="M110 80v40M100 104q10 14 20 0" stroke="{c}" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="160" cy="44" r="12" fill="#f2b134"/><circle cx="54" cy="40" r="6" fill="{c}" opacity=".6"/>'''
    elif sez == "pulizia":
        body = f'''<ellipse cx="110" cy="184" rx="78" ry="10" fill="#0003"/><circle cx="110" cy="140" r="58" fill="#fff"/><circle cx="110" cy="140" r="58" fill="none" stroke="#163a5f" stroke-width="8"/><circle cx="110" cy="140" r="22" fill="{c}"/><circle cx="110" cy="140" r="8" fill="#fff"/><rect x="88" y="88" width="44" height="10" rx="5" fill="#163a5f"/><path d="M40 70q10-18 22 0t22 0" stroke="{c}" stroke-width="6" fill="none" stroke-linecap="round" opacity=".7"/><path d="M140 52q10-18 22 0t22 0" stroke="#f2b134" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="62" cy="40" r="7" fill="#f2b134"/>'''
    else:
        body = f'''<ellipse cx="110" cy="186" rx="70" ry="9" fill="#0003"/><path d="M40 112 110 54l70 58v68H40z" fill="#fff" stroke="#163a5f" stroke-width="8" stroke-linejoin="round"/><rect x="92" y="130" width="36" height="50" rx="6" fill="{c}"/><circle cx="110" cy="100" r="16" fill="#163a5f"/><circle cx="110" cy="100" r="7" fill="#f2b134"/><path d="M150 40a34 34 0 0 1 0 40M162 30a50 50 0 0 1 0 60" stroke="{c}" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="52" cy="52" r="8" fill="#f2b134"/>'''
    return f'<svg viewBox="0 0 220 200" width="{size}" height="{int(size*200/220)}" aria-hidden="true">{body}</svg>'

def didascalia_img(a):
    """Foto vere con licenza libera (Pixabay): il Motore scrive FONTE:PIXABAY nel JPEG. Le altre sono generate con IA."""
    try:
        with open(a.get("img") or "", "rb") as f:
            if b"FONTE:PIXABAY" in f.read(4096): return "Foto illustrativa"
    except Exception: pass
    return "Immagine illustrativa generata con IA"

def cover(a):
    """Copertina: immagine se presente, altrimenti illustrazione generata."""
    sez = a.get("sez", "cucina"); col, bg = SEZ.get(sez, SEZ["cucina"])[2:4]
    if a.get("img"): return f'<img src="{E(a["img"])}" alt="{E(a.get("img_alt") or a["titolo"])}" loading="lazy">'
    return f'<div class="cov" style="--c:{col};--b:{bg}">{illu(sez, 150)}</div>'

LOGO = '<svg width="34" height="34" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="#163a5f"/><circle cx="16" cy="16" r="11" fill="none" stroke="#f2b134" stroke-width="1.6"/><path class="ago" d="M16 6l3.4 10L16 26l-3.4-10z" fill="#f2b134"/><circle cx="16" cy="16" r="1.8" fill="#fff"/></svg>'
ICON = {"tg": '<svg viewBox="0 0 24 24" width="18" height="18"><path fill="currentColor" d="M21.9 4.6 18.7 19c-.2 1-.9 1.3-1.7.8l-4.8-3.5-2.3 2.2c-.3.3-.5.5-1 .5l.3-4.9 8.9-8c.4-.3-.1-.5-.6-.2l-11 6.9-4.7-1.5c-1-.3-1-1 .2-1.5L20.6 3.4c.8-.3 1.6.2 1.3 1.2z"/></svg>',
        "pin": '<svg viewBox="0 0 24 24" width="18" height="18"><path fill="currentColor" d="M12 2a10 10 0 0 0-3.6 19.3c-.1-.8-.2-2 0-2.9l1.3-5.4s-.3-.7-.3-1.6c0-1.5.9-2.6 1.9-2.6.9 0 1.4.7 1.4 1.5 0 .9-.6 2.3-.9 3.6-.3 1.1.6 2 1.7 2 2 0 3.5-2.1 3.5-5.2 0-2.7-2-4.6-4.8-4.6-3.3 0-5.2 2.5-5.2 5 0 1 .4 2.1.9 2.7l.1.4-.3 1.3c-.1.2-.2.3-.4.2-1.5-.7-2.4-2.8-2.4-4.6 0-3.7 2.7-7.2 7.8-7.2 4.1 0 7.3 2.9 7.3 6.9 0 4.1-2.6 7.4-6.2 7.4-1.2 0-2.3-.6-2.7-1.4l-.7 2.8c-.3 1-1 2.3-1.5 3.1A10 10 0 1 0 12 2z"/></svg>',
        "wa": '<svg viewBox="0 0 24 24" width="18" height="18"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.6 14.1c-.2.7-1.4 1.3-1.9 1.3-.5.1-1.1.1-1.8-.1-.4-.1-1-.3-1.7-.6-3-1.3-4.9-4.3-5.1-4.5-.1-.2-1.2-1.6-1.2-3.1 0-1.4.8-2.2 1-2.5.3-.3.6-.4.8-.4h.6c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.3 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.8 1.3 1.6 2.1 1.1 1 2.1 1.3 2.4 1.4.3.2.5.1.6 0l.9-1c.2-.3.4-.2.7-.1l2 .9c.3.2.5.2.5.4.1.1.1.7-.1 1.4z"/></svg>',
        "link": '<svg viewBox="0 0 24 24" width="18" height="18"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg>'}

NAV = "".join(f'<a href="{k}.html" data-s="{k}">{v[0]}</a>' for k, v in SEZ.items())
DISC = '<p class="disc">Bussola Acquisti partecipa a programmi di affiliazione: se acquisti tramite alcuni link potremmo ricevere una commissione, senza costi in più per te. <a href="affiliazione.html">Come funziona</a></p>'

TITOLARE = "Mauro Filippini"
PIVA = "03789600123"
_MAIL = "sciame.affiliate@gmail.com"
def mail_nascosta():
    enc = "".join(f"&#{ord(c)};" for c in _MAIL)
    return f'<a href="&#109;&#97;&#105;&#108;&#116;&#111;&#58;{enc}" rel="nofollow">{enc}</a>'
# crescita (26/12): guide da mettere in evidenza in home (stagione + guide collegate agli Short). Si aggiorna a mano.
PIU_CERCATE = ["saldi-di-gennaio-come-capire-se-lo-sconto-e-vero", "avanzi-del-cenone-quanto-durano-in-frigo-e-come-conservarli", "forno-incrostato-come-pulirlo-senza-rovinarlo", "piano-induzione-come-pulirlo-senza-graffiarlo", "macchie-di-vino-rosso-sulla-tovaglia-come-toglierle", "cera-di-candela-sulla-tovaglia-come-toglierla", "stendino-elettrico-riscaldato-conviene-come-sceglierlo", "deumidificatore-per-casa-capacita-rumore-e-consumi", "muffa-sui-muri-come-toglierla-e-non-farla-tornare", "rilevatore-di-fumo-o-di-calore-smart-per-la-cucina", "cappa-della-cucina-unta-come-pulire-i-filtri-e-quando-cambiarli", "sensore-di-movimento-pir-microonde-o-mmwave", "friggitrice-ad-aria-a-cestello-o-a-fornetto-quale-scegliere", "coltello-da-pane-come-sceglierlo"]
# crescita (28/12 18:00): chi guarda uno Short e apre il "link in bio" arriva in HOME e non trova la guida del video (0 clic da Google, 9 clic Amazon in 30 giorni).
# In cima alla home: "Hai visto un nostro video?" con la scritta del video (quella che lo spettatore ricorda), la guida e il bottone prodotto. Si aggiorna a mano, il più nuovo per primo.
# crescita (2/1 12:10): la home riceve ingressi dai video (9 dal 1/1) ma mostrava solo i primi 12 della lista: gli Short del 1-2/1 (coperta, coltello da pane, aspirapolvere, deumidificatore) non c'erano. Aggiunti in cima, con la scritta di copertina.
# crescita (2/1 18:10): aggiunto lo Short lavandino del 2/1 (11 visualizzazioni), mancava in cima.
DAI_VIDEO = [("Lavandino intasato? Per il grasso serve la sonda", "lavandino-intasato-ventosa-pompa-o-sonda-a-molla-quale-usare", "sonde"), ("Deumidificatore: i litri in etichetta ingannano", "deumidificatore-per-casa-capacita-rumore-e-consumi"), ("Per chi è allergico serve il sacco", "aspirapolvere-con-sacco-o-senza-quale-conviene"), ("Sudi la notte? Serve la lana, non il pile", "coperta-in-lana-o-in-pile-quale-tiene-piu-caldo"), ("Tagliare il pane senza schiacciare la mollica", "coltello-da-pane-come-sceglierlo"), ("L'errore che rovina le tue padelle", "utensili-per-padella-antiaderente-legno-silicone-o-plastica"), ("Per la pizza serve la spirale", "impastatrice-per-pizza-e-pane-come-sceglierla"), ("Pavimento sporco per lo zerbino sbagliato", "zerbino-d-ingresso-come-scegliere-il-materiale"), ("Dormi al caldo senza sprecare corrente", "scaldasonno-come-sceglierlo"), ("Teglia forata o liscia per la pizza?", "teglia-da-forno-microforata-o-liscia-quale-scegliere-per-pane-e-pizza"), ("Addio macchie di sugo e olio", "macchie-di-olio-e-sugo-sulla-tovaglia-come-toglierle"), ("Tritaverdure a corda o a pressione?", "tritaverdure-a-corda-o-a-pressione-quale-scegliere"), ("Non rovinare il parquet col vapore", "come-scegliere-pulitore-a-vapore"), ("Gasatore d'acqua: vetro o plastica?", "gasatore-d-acqua-bottiglia-di-vetro-o-di-plastica"), ("Wok in acciaio o antiaderente?", "wok-acciaio-al-carbonio-o-antiaderente"), ("Pentola a pressione: acciaio o alluminio?", "pentola-a-pressione-acciaio-o-alluminio"), ("La padella graffiata è pericolosa?", "padella-antiaderente-graffiata-quando-cambiarla"), ("Lavasciuga o due macchine?", "lavasciuga-o-lavatrice-e-asciugatrice-quale-conviene"), ("Bagni la polvere secca del tappeto?", "lavatappeti-o-battitappeto-quale-serve-per-il-tappeto-macchiato"), ("Regali inutili in cucina?", "regali-per-chi-ama-cucinare-sotto-25-euro"), ("La carne nel freezer diventa secca?", "sacchetti-o-contenitori-per-il-freezer-cosa-usare-per-non-rovinare-il-cibo"), ("Cappa senza scarico: serve davvero?", "cappa-aspirante-o-filtrante-quale-scegliere-se-non-hai-lo-scarico"), ("Aspirapolvere rotto dopo il camino?", "aspiracenere-o-aspiratutto-per-camino-e-stufa-a-pellet"), ("Spaghetti di zucchine senza sprechi", "taglia-verdure-a-spirale-a-manovella-o-tascabile-quale-scegliere"), ("Butti pentole sull'induzione nuova?", "disco-adattatore-per-induzione-o-pentole-nuove-cosa-conviene"), ("Stufato duro? Sbagli pentola", "pentola-cottura-lenta-o-pentola-a-pressione-elettrica"), ("Dove va l'acqua dello stendino elettrico?", "stendino-elettrico-riscaldato-conviene-come-sceglierlo"), ("La luce in bagno si spegne?", "sensore-di-movimento-pir-microonde-o-mmwave"), ("Il vapore della pasta fa suonare l'allarme?", "rilevatore-di-fumo-o-di-calore-smart-per-la-cucina"), ("Piano cottura rigato?", "spugna-verde-o-panno-in-microfibra-cosa-usare-per-non-graffiare"), ("La cappa della cucina non aspira?", "cappa-della-cucina-unta-come-pulire-i-filtri-e-quando-cambiarli")]
# crescita (29/12 12:00): indirizzi brevi da dire e scrivere negli Short (bussolaacquisti.it/scaldasonno). Su TikTok non c'è link in bio sotto 1000 follower
# e nei Short YouTube i link non si cliccano: chi guarda deve poter SCRIVERE l'indirizzo e arrivare dritto alla guida, non alla home.
# Pagine minime: noindex, canonical verso la guida, rimando immediato. Non entrano in sitemap. Nome breve = una parola che si dice a voce.
BREVI = {"friggitriceforno": "friggitrice-ad-aria-o-forno-quanto-risparmi-in-bolletta", "piastrainduzione": "piastra-a-induzione-portatile-come-sceglierla", "scaldasonno": "scaldasonno-come-sceglierlo", "tappeto": "lavatappeti-o-battitappeto-quale-serve-per-il-tappeto-macchiato", "regali": "regali-per-chi-ama-cucinare-sotto-25-euro", "freezer": "sacchetti-o-contenitori-per-il-freezer-cosa-usare-per-non-rovinare-il-cibo", "cappa": "cappa-aspirante-o-filtrante-quale-scegliere-se-non-hai-lo-scarico", "filtricappa": "cappa-della-cucina-unta-come-pulire-i-filtri-e-quando-cambiarli", "camino": "aspiracenere-o-aspiratutto-per-camino-e-stufa-a-pellet", "zucchine": "taglia-verdure-a-spirale-a-manovella-o-tascabile-quale-scegliere", "induzione": "disco-adattatore-per-induzione-o-pentole-nuove-cosa-conviene", "stufato": "pentola-cottura-lenta-o-pentola-a-pressione-elettrica", "stendino": "stendino-elettrico-riscaldato-conviene-come-sceglierlo", "luce": "sensore-di-movimento-pir-microonde-o-mmwave", "fumo": "rilevatore-di-fumo-o-di-calore-smart-per-la-cucina", "pianocottura": "spugna-verde-o-panno-in-microfibra-cosa-usare-per-non-graffiare", "padella": "utensili-per-padella-antiaderente-legno-silicone-o-plastica", "saldi": "saldi-di-gennaio-come-capire-se-lo-sconto-e-vero", "muffa": "muffa-sui-muri-come-toglierla-e-non-farla-tornare", "deumidificatore": "deumidificatore-per-casa-capacita-rumore-e-consumi", "caffe": "calcare-nella-macchina-del-caffe-come-toglierlo-senza-rovinarla", "friggitrice": "friggitrice-ad-aria-a-cestello-o-a-fornetto-quale-scegliere", "bianchi": "detersivo-in-polvere-o-liquido-per-i-capi-bianchi-quale-li-tiene-bianchi", "pastiglie": "detersivo-per-lavastoviglie-pastiglie-o-gel", "pasta": "macchina-per-la-pasta-a-rulli-o-a-estrusione-quale-scegliere", "frigoamericano": "frigorifero-americano-o-combinato-quale-scegliere", "planetaria": "planetaria-a-testa-reclinabile-o-con-ciotola-sollevabile-quale-scegliere", "tritaverdure": "tritaverdure-a-corda-o-a-pressione-quale-scegliere", "gasatore": "gasatore-d-acqua-bottiglia-di-vetro-o-di-plastica", "lavastoviglie": "lavastoviglie-nuova-come-sceglierla", "sottovuoto": "macchina-per-il-sottovuoto-come-sceglierla", "doccia": "calcare-sul-box-doccia-come-toglierlo-e-non-farlo-tornare", "termosifoni": "spazzola-per-termosifoni-quale-scegliere-per-togliere-la-polvere-tra-gli-elementi", "gommamagica": "gomma-magica-dove-usarla-e-dove-rovina-le-superfici", "schiacciapatate": "schiacciapatate-o-passaverdure-quale-scegliere-per-gnocchi-e-pure", "termometro": "termometro-da-cucina-a-sonda-o-istantaneo-quale-scegliere", "polvere": "piumino-o-panno-per-la-polvere-quale-scegliere", "insalata": "centrifuga-per-insalata-a-manovella-o-a-tirante-quale-scegliere", "pietrapizza": "pietra-refrattaria-o-lastra-d-acciaio-per-la-pizza-quale-scegliere", "scolapasta": "quale-scolapasta-scegliere-misura-fori-e-materiale", "microonde": "microonde-sporco-come-pulirlo-e-togliere-gli-odori", "eco": "programma-eco-della-lavastoviglie-perche-dura-tanto-e-quando-usarlo", "teglia": "teglia-da-forno-incrostata-come-pulirla", "caraffa": "caraffa-filtrante-o-filtro-al-rubinetto-quale-scegliere", "sugo": "macchie-di-olio-e-sugo-sulla-tovaglia-come-toglierle", "congelatore": "frigorifero-con-freezer-o-congelatore-separato-quale-scegliere", "graffiata": "padella-antiaderente-graffiata-quando-cambiarla", "differenziata": "pattumiera-differenziata-a-scomparti-o-secchi-separati", "piumoni": "sacchetti-sottovuoto-per-vestiti-e-piumoni-come-sceglierli", "teiera": "teiera-in-ghisa-vetro-o-ceramica-quale-scegliere", "moka": "moka-in-alluminio-o-in-acciaio-quale-scegliere", "timer": "timer-per-prese-meccanico-o-digitale-per-scaldabagno-e-luci", "umidificatore": "umidificatore-per-camera-da-letto-a-caldo-o-a-ultrasuoni", "montalatte": "montalatte-elettrico-o-frullino-a-pile-quale-scegliere", "pallini": "pallini-sui-maglioni-levapelucchi-elettrico-o-pettine", "mandolina": "mandolina-da-cucina-come-sceglierla", "grattugia": "grattugia-elettrica-o-manuale-quale-scegliere", "colino": "colino-per-brodo-e-creme-quale-scegliere", "bicchieri": "bicchieri-opachi-dopo-la-lavastoviglie-come-farli-tornare-brillanti", "argento": "posate-d-argento-annerite-come-pulirle-senza-rovinarle", "sfiato": "termosifone-freddo-in-alto-come-sfiatarlo-e-pulirlo", "frigo": "frigorifero-che-puzza-come-pulirlo-e-togliere-gli-odori", "mocio": "mocio-scopa-a-spruzzo-o-spazzolone-cosa-usare-per-lavare-i-pavimenti", "portapranzo": "portapranzo-per-il-lavoro-quale-scegliere", "bilancia": "bilancia-da-cucina-quale-comprare", "casanuova": "cosa-regalare-per-la-casa-nuova-sotto-50-euro", "cera": "cera-di-candela-sulla-tovaglia-come-toglierla", "lampadine": "lampadine-smart-per-il-soggiorno-quali-scegliere", "presaesterno": "presa-smart-da-esterno-come-sceglierla", "tritacarne": "tritacarne-elettrico-o-accessorio-per-robot-da-cucina-quale-scegliere", "ricarica": "stazione-di-ricarica-per-piu-telefoni-come-sceglierla", "lavavetri": "lavavetri-a-batteria-conviene-o-basta-il-panno", "lavasciuga": "lavasciuga-o-lavatrice-e-asciugatrice-quale-conviene", "stufetta": "stufetta-elettrica-quale-consuma-meno-e-quale-scegliere", "frusta": "come-scegliere-una-frusta-da-cucina", "robotoscopa": "robot-aspirapolvere-o-scopa-elettrica-quale-scegliere", "vino": "macchie-di-vino-rosso-sulla-tovaglia-come-toglierle", "regalicaffe": "regali-per-chi-ama-il-caffe-sotto-50-euro", "avanzi": "avanzi-del-cenone-quanto-durano-in-frigo-e-come-conservarli", "affettatrice": "affettatrice-per-casa-lama-inclinata-o-dritta", "fornomicroonde": "forno-a-microonde-come-sceglierlo", "pentolabruciata": "pentola-bruciata-come-pulirla-senza-rovinarla", "estrattore": "frullatore-centrifuga-o-estrattore-quale-scegliere", "barattoli": "barattoli-sottovuoto-per-alimenti-vetro-o-plastica", "lavatrice": "lavatrice-per-spazi-piccoli-carica-dall-alto-o-poco-profonda", "sfilettare": "coltello-per-sfilettare-o-disossare-quale-scegliere", "finestre": "sensore-di-vibrazione-per-finestre-come-funziona-e-dove-metterlo", "gas": "valvola-sicurezza-gas-cucina-quale-scegliere", "lavaggio": "lavastoviglie-non-lava-bene-cosa-controllare", "telecamera": "telecamera-per-interni-fissa-o-che-ruota", "forno": "forno-incrostato-come-pulirlo-senza-rovinarlo", "filtrote": "filtro-per-te-sfuso-cestello-pinza-o-palla", "spremiagrumi": "spremiagrumi-elettrico-a-cono-o-a-leva-quale-scegliere", "regali100": "regali-per-chi-ama-cucinare-sotto-100-euro", "assorbiumidita": "assorbiumidita-o-deumidificatore-quale-scegliere", "regalitech": "regali-tecnologici-per-la-casa-sotto-50-euro", "tende": "tende-automatiche-a-batteria-o-alla-corrente", "carrello": "carrello-pulizie-o-cestino-portatile-cosa-scegliere", "termostato": "termostato-smart-a-pile-o-collegato-alla-corrente", "meteo": "stazione-meteo-wifi-per-casa-come-sceglierla", "barbecue": "spazzola-per-barbecue-come-sceglierla", "vapore": "cestello-per-cottura-a-vapore-bambu-o-acciaio", "cassaforte": "cassaforte-per-casa-come-sceglierla", "gasoinduzione": "piano-cottura-gas-o-induzione-quale-scegliere", "idropulitrice": "idropulitrice-a-batteria-o-con-filo-quale-scegliere", "irrigazione": "programmatore-irrigazione-da-rubinetto-come-sceglierlo", "scolapiatti": "scolapiatti-da-appoggio-nel-pensile-o-sopra-il-lavello", "ultrasuoni": "pulitore-a-ultrasuoni-per-gioielli-e-occhiali", "pirofila": "pirofila-vetro-o-ceramica-quale-scegliere", "coltellopane": "coltello-da-pane-come-sceglierlo", "interruttore": "interruttore-smart-o-modulo-dietro-il-pulsante", "pianoinduzione": "piano-induzione-come-pulirlo-senza-graffiarlo", "microfibra": "panni-in-microfibra-per-vetri-liscio-o-nido-d-ape", "fornettopizza": "fornetto-elettrico-per-pizza-come-sceglierlo", "monossido": "rilevatore-gas-e-monossido-smart-come-sceglierlo", "allagamento": "valvola-acqua-smart-antiallagamento-come-sceglierla", "santoku": "coltello-da-chef-o-santoku-quale-scegliere", "pressione": "pentola-a-pressione-acciaio-o-alluminio", "ghisa": "padella-ghisa-o-acciaio-inox", "consumi": "presa-smart-con-misurazione-consumi-come-sceglierla", "sousvide": "roner-sous-vide-come-sceglierlo", "zonafredda": "friggitrice-zona-fredda-o-tradizionale", "co2": "sensore-co2-smart-come-sceglierlo", "acari": "battimaterasso-antiacaro-come-sceglierlo", "tapparelle": "attuatore-smart-per-tapparelle-come-sceglierlo", "macinacaffe": "macinacaffe-a-lame-o-a-macine-quale-scegliere", "wok": "wok-acciaio-al-carbonio-o-antiaderente", "bollitore": "bollitore-con-temperatura-regolabile-o-tradizionale", "riso": "cuociriso-elettrico-o-vaporiera-quale-scegliere", "fughe": "spazzola-per-fughe-o-idropulitrice-con-lavasuperfici", "videocitofono": "videocitofono-smart-memoria-locale-o-cloud", "casseruola": "casseruola-ghisa-smaltata-o-alluminio-pressofuso", "pane": "macchina-del-pane-una-o-due-pale-come-sceglierla", "serratura": "serratura-smart-impronta-o-smartphone-come-sceglierla", "briciole": "aspirabriciole-senza-fili-come-sceglierlo", "zerbino": "zerbino-d-ingresso-come-scegliere-il-materiale", "scopa": "scopa-elettrica-senza-fili-come-sceglierla", "termoigrometro": "termoigrometro-smart-o-classico-come-sceglierlo", "opentherm": "termostato-smart-opentherm-o-on-off-quale-scegliere", "minipimer": "frullatore-a-immersione-come-sceglierlo", "lavapavimenti": "lavapavimenti-a-vapore-o-a-batteria-per-pavimenti-delicati", "tagliere": "tagliere-in-polietilene-o-legno-quale-scegliere", "affilacoltelli": "affilacoltelli-manuale-o-elettrico-come-scegliere", "purificatore": "purificatore-d-aria-per-allergie-filtri-hepa-spiegati-semplici", "valvole": "valvole-termostatiche-smart-come-sceglierle", "impastatrice": "impastatrice-per-pizza-e-pane-come-sceglierla", "peli": "robot-aspirapolvere-per-peli-di-animali", "robotcucina": "come-scegliere-robot-da-cucina", "pulitorevapore": "come-scegliere-pulitore-a-vapore", "videocamera": "come-scegliere-videocamera-wifi-casa", "tegliapizza": "teglia-da-forno-microforata-o-liscia-quale-scegliere-per-pane-e-pizza", "macchinapane": "macchina-del-pane-o-forno-di-casa-quale-conviene", "coperta": "coperta-in-lana-o-in-pile-quale-tiene-piu-caldo", "aspirapolvere": "aspirapolvere-con-sacco-o-senza-quale-conviene", "tovaglia": "tovaglia-antimacchia-o-di-cotone-quale-scegliere"}   # crescita-8 (29/12): un indirizzo breve per OGNI guida (prima 20), cosi' ogni Short chiude con bussolaacquisti.it/<parola> della sua guida
# crescita-39 (2/1): le guide nuove (coperta, aspirapolvere, tovaglia) non avevano la parola breve: gli Short uscivano con l'indirizzo
# lungo in riga 1 della descrizione e in chiusura solo "BUSSOLAACQUISTI.IT" (home). Ora ogni guida senza parola ne riceve una in automatico
# (prima parola utile dello slug, poi due parole unite) e l'elenco completo va in _brevi.json, che il Motore legge insieme a BREVI.
_VUOTE_BREVI = {"come", "quale", "quali", "scegliere", "sceglierla", "sceglierlo", "conviene", "cosa", "della", "delle", "degli", "per", "con", "senza", "dove", "quando"}
def completa_brevi(slugs):
    usati = set(BREVI) | set(SINONIMI)
    for sl in sorted(slugs):
        if sl in BREVI.values(): continue
        w = [x for x in sl.split("-") if len(x) >= 4 and x not in _VUOTE_BREVI]
        for cand in w[:1] + ["".join(w[:2])] + [w[0] + str(i) for i in range(2, 9)] if w else []:
            if re.fullmatch(r"[a-z0-9]{3,20}", cand) and cand not in usati and not os.path.exists(f"{cand}.html"):
                BREVI[cand] = sl; usati.add(cand); break
    json.dump(BREVI, open("_brevi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
def scrivi_brevi(slugs):
    for b, sl in BREVI.items():
        if sl not in slugs or os.path.exists(f"{sl}.html") is False: continue
        if f"{b}.html" in slugs: continue
        with open(f"{b}.html", "w", encoding="utf-8") as f: f.write(f'<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><meta name="robots" content="noindex, follow"><link rel="canonical" href="{URL}/{sl}.html"><meta http-equiv="refresh" content="0; url={sl}.html?da=video"><title>Bussola Acquisti</title><script>location.replace("{sl}.html?da=video"+location.hash)</script></head><body><p><a href="{sl}.html">Vai alla guida</a></p></body></html>\n')
# crescita-38 (1/1): prima non esisteva 404.html -> chi scriveva a mano l'indirizzo dello Short con una lettera maiuscola, una "/" finale,
# un errore di battitura o una parola vicina (pizza, scaldaletto, zerbini) finiva sulla pagina d'errore di GitHub, senza contatore e senza guida.
# Ora la 404 corregge l'indirizzo (minuscole, accenti, "/" finale, parole vicine, errori fino a 2 lettere) e porta alla guida con ?da=video.
SINONIMI = {"pizza": "impastatrice", "impasto": "impastatrice", "impastatrici": "impastatrice", "spirale": "impastatrice", "scaldaletto": "scaldasonno",
            "coperte": "coperta", "pile": "coperta", "copertaelettrica": "scaldasonno", "termocoperta": "scaldasonno", "zerbini": "zerbino", "tappetino": "zerbino",
            "padelle": "graffiata", "teglie": "teglia", "friggitriceadaria": "friggitrice", "aspirapolveri": "aspirapolvere", "tovaglie": "tovaglia", "deumidificatori": "deumidificatore"}
def scrivi_404(slugs):
    mappa = {b: sl for b, sl in BREVI.items() if sl in slugs}
    mappa.update({k: mappa[v] for k, v in SINONIMI.items() if v in mappa and k not in mappa})
    top = [("impastatrice", "Impastatrice per pizza e pane: come sceglierla"), ("scaldasonno", "Scaldasonno: come sceglierlo"),
           ("zerbino", "Zerbino d'ingresso: quale materiale"), ("tegliapizza", "Teglia forata o liscia per pizza e pane"), ("saldi", "Saldi: come capire se lo sconto è vero")]
    lista = "".join(f'<li><a href="/{mappa[b]}.html?da=video">{E(t)}</a></li>' for b, t in top if b in mappa)
    dati = json.dumps({"m": mappa, "s": sorted(slugs)}, ensure_ascii=False, separators=(",", ":"))
    js = open("_404.js", encoding="utf-8").read().replace("__DATI__", dati) if os.path.exists("_404.js") else ""
    testa = (f'<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">'
             f'<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; script-src \'self\' \'unsafe-inline\'; style-src \'self\' \'unsafe-inline\'; connect-src https://abacus.jasoncameron.dev; img-src \'self\' data:">'
             f'<title>Ti portiamo alla guida | {SITE}</title><link rel="stylesheet" href="/stile.css?v={OGGI:%Y%m%d}h"></head><body>\n')
    corpo = (f'<main class="wrap" style="padding:2rem 1rem;max-width:640px"><h1>Questa pagina non c\'è, ma la guida sì</h1>'
             f'<p>L\'indirizzo scritto non esiste. Ecco le guide più cercate da chi arriva dai nostri video:</p><ul style="line-height:2">{lista}</ul>'
             f'<p><a class="btn" href="/">Tutte le guide di {SITE}</a></p>'
             f'<p style="font-size:.9rem;opacity:.8">Le guide contengono link affiliati: se compri, riceviamo una piccola commissione senza costi per te. Testi preparati con l\'aiuto dell\'intelligenza artificiale e controllati.</p></main></body></html>\n')
    with open("404.html", "w", encoding="utf-8") as f: f.write(testa + "<script>" + js + "</script>\n" + corpo)
NOINDEX = {"note-legali.html", "privacy.html", "cookie.html"}   # pagine legali fuori dai risultati di Google

def page(fn, title, desc, body, sez="", jsonld=None, og_img=None):
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    canon = f"{URL}/{'' if fn == 'index.html' else fn}"
    with open(fn, "w", encoding="utf-8") as f: f.write(f'''<!DOCTYPE html>
<html lang="it" data-sez="{sez}"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self' data:; connect-src 'self' https://abacus.jasoncameron.dev; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests"><meta name="referrer" content="strict-origin-when-cross-origin"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="impact-site-verification" value="eb4c56ec-c390-46b8-8f1f-e79e2d67b57c">
<title>{E(title)}</title>{'<meta name="robots" content="noindex, follow">' if fn in NOINDEX else ''}<meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}"><meta property="og:locale" content="it_IT"><meta property="og:image" content="{URL}/og-bussola.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#163a5f"><link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='15' fill='%23163a5f'/%3E%3Cpath d='M16 6l3.4 10L16 26l-3.4-10z' fill='%23f2b134'/%3E%3C/svg%3E">

<link rel="stylesheet" href="stile.css?v={OGGI:%Y%m%d}h">{ld}
<script>try{{if(localStorage.tema==="scuro")document.documentElement.classList.add("scuro")}}catch(e){{}}</script>
</head><body>
<div id="prog" aria-hidden="true"></div>
<header class="top"><div class="wrap hd"><a class="logo" href="index.html">{LOGO}<span>Bussola<b>Acquisti</b></span></a>
<nav class="nav">{NAV}</nav>
<div class="act"><button class="ib" id="bCerca" aria-label="Cerca una guida"><svg viewBox="0 0 24 24" width="20" height="20"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="m20 20-3.5-3.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span>Cerca</span><kbd>/</kbd></button>
<button class="ib" id="bTema" aria-label="Cambia tema chiaro o scuro"><svg viewBox="0 0 24 24" width="20" height="20"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" fill="currentColor"/></svg></button></div></div></header>
<main>{body}</main>
<section class="cta wrap"><div><h2>Una guida nuova ogni giorno</h2><p>Seguici dove preferisci: ti avvisiamo quando esce una guida utile per la tua casa.</p></div><div class="row"><a class="btn tg" href="{TG}" rel="noopener">{ICON["tg"]} Canale Telegram</a><a class="btn pin" href="{PIN}" rel="noopener">{ICON["pin"]} Pinterest</a></div></section>
<footer><div class="wrap ft"><div><a class="logo" href="index.html">{LOGO}<span>Bussola<b>Acquisti</b></span></a><p>Guide all'acquisto chiare e indipendenti per casa, cucina e tecnologia.</p></div>
<div><h4>Sezioni</h4>{NAV}</div><div><h4>Il progetto</h4><a href="chi-siamo.html">Chi siamo e come lavoriamo</a><a href="affiliazione.html">Affiliazione</a><a href="privacy.html">Privacy</a><a href="cookie.html">Cookie</a></div></div>
<p class="wrap cp">© {OGGI.year} {SITE} · Nessun cookie di tracciamento · In qualità di Affiliato Amazon, Bussola Acquisti riceve un guadagno dagli acquisti idonei; anche altri link possono generare una commissione, senza costi per te. <a href="affiliazione.html">Dettagli</a> · P.IVA {PIVA} · <a href="note-legali.html">Note legali</a></p></footer>
<div id="cerca" class="modal" hidden><div class="mbox" role="dialog" aria-label="Cerca"><input id="q" type="search" placeholder="Cosa vuoi comprare? es. robot aspirapolvere" autocomplete="off"><ul id="ris"></ul><p class="hint">Invio per aprire · Esc per chiudere</p></div></div>
<script src="app.js?v={OGGI:%Y%m%d}" defer></script>
<script src="conta.js?v={OGGI:%Y%m%d}" defer></script>
</body></html>''')

def card(a, big=False):
    sez = a.get("sez", "cucina"); n = SEZ.get(sez, SEZ["cucina"])
    return f'''<a class="card{' big' if big else ''}" href="{a["slug"]}.html" style="--c:{n[2]};--b:{n[3]}">{cover(a)}<div class="cb"><span class="tag">{n[0]}</span><h3>{E(a["titolo"])}</h3><p>{E(a["desc"])}</p><span class="meta">{max(2, round(words(a["html"])/220))} min di lettura</span></div></a>'''

def quiz_html(q):
    if not q: return ""
    dom = "".join(f'''<fieldset class="qd" data-i="{i}"><legend>{E(d["q"])}</legend>{"".join(f'<label><input type="radio" name="q{i}" value="{E(o[1])}"><span>{E(o[0])}</span></label>' for o in d["opzioni"])}</fieldset>''' for i, d in enumerate(q["domande"]))
    ris = json.dumps(q["risultati"], ensure_ascii=False).replace("<", "\\u003c")
    return f'''<section class="quiz" id="quiz"><div class="qh"><span class="tag">Test rapido</span><h2>Quale fa per te? Rispondi a {len(q["domande"])} domande</h2></div><form>{dom}<button type="button" class="btn" data-quiz>Scopri il risultato</button><div class="qr" hidden></div></form><script type="application/json" class="qdata">{ris}</script></section>'''

def faq_html(f):
    if not f: return ""
    return '<section class="faq" id="faq"><h2>Domande frequenti</h2>' + "".join(f'<details><summary>{E(x["q"])}</summary><p>{E(x["a"])}</p></details>' for x in f) + "</section>"

# crescita (27/12 14:00): prima ogni guida linkava sempre le stesse 3 guide (le prime della sezione): link interni inutili per Google e per chi legge.
# Ora 6 guide davvero vicine per argomento: somiglianza tra titolo, descrizione e punti chiave (parole rare pesano di più), a parità stessa sezione.
import math
_STOP = set("a ad al alla alle allo agli ai anche che chi ci come con conviene cosa da dal dalla dai dei del della delle dello degli di e ed è fa fare fino gli i il in la le lo ma meglio mai nel nella nei non o per piu più qual quale quali quando quanto se senza si sono su sul sulla tra tuo tua tuoi un una uno va vale vs scegliere sceglierlo sceglierla sceglierne comprare usare serve servono basta guida modello modelli prima dopo ogni anni anno euro casa davvero tutto tutti questo questa quella quello sempre spesso molto poco più meno così bene solo".split())
def _parole(x):
    t = " ".join([x["slug"].replace("-", " "), x["titolo"], x.get("desc", ""), " ".join(x.get("punti") or [])]).lower()
    return [w[:7] for w in re.sub(r"[^a-zàèéìòù0-9]+", " ", t).split() if len(w) > 3 and w not in _STOP]
_VEC = {}
def _vettori(arts):
    if _VEC.get("n") == len(arts): return _VEC["v"]
    docs = {x["slug"]: _parole(x) for x in arts}
    df = {}
    for ws in docs.values():
        for w in set(ws): df[w] = df.get(w, 0) + 1
    N = len(arts); v = {}
    for k, ws in docs.items():
        tf = {}
        for w in ws: tf[w] = tf.get(w, 0) + 1
        vec = {w: c * math.log(N / df[w]) for w, c in tf.items() if df[w] > 1}
        nrm = math.sqrt(sum(q * q for q in vec.values())) or 1
        v[k] = {w: q / nrm for w, q in vec.items()}
    _VEC.update(n=len(arts), v=v); return v
def correlate(a, arts, n=6):
    v = _vettori(arts); va = v[a["slug"]]
    cand = []
    for i, x in enumerate(arts):
        if x["slug"] == a["slug"]: continue
        vx = v[x["slug"]]
        sim = sum(q * vx.get(w, 0) for w, q in va.items())
        cand.append((-(sim + (0.03 if x.get("sez") == a.get("sez") else 0)), i, x))
    cand.sort(key=lambda c: (c[0], c[1]))
    return [c[2] for c in cand[:n]]

def _hash_art(a):
    import hashlib
    return hashlib.sha1(json.dumps({k: v for k, v in a.items() if k != "slug"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]

def date_vere(arts):
    """crescita-27 (31/12): data di pubblicazione e di ultima modifica VERA di ogni guida (_date.json: pub, mod, hash del contenuto).
    Prima ogni ricostruzione scriveva la data di oggi su tutte le pagine (\"Aggiornata il\", dateModified, lastmod della sitemap):
    Google usa lastmod solo se e' attendibile, e una data cambiata senza cambiare il testo non e' onesta col lettore.
    La data si sposta solo quando il testo della guida in _articoli.json cambia davvero."""
    try: dt = json.load(open("_date.json", encoding="utf-8"))
    except Exception: dt = {}
    oggi = OGGI.isoformat(); cambiato = False
    for a in arts:
        h = _hash_art(a); d = dt.get(a["slug"])
        if not d: dt[a["slug"]] = {"pub": oggi, "mod": oggi, "h": h}; cambiato = True
        elif d.get("h") != h: d["mod"] = oggi; d["h"] = h; cambiato = True
    if cambiato:
        json.dump(dt, open("_date.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    return dt

def data_it(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {MESI[d.month-1]} {d.year}"

def main():
    arts = json.load(open("_articoli.json", encoding="utf-8"))
    DT = date_vere(arts)
    extra = json.load(open("_extra.json", encoding="utf-8")) if os.path.exists("_extra.json") else {}
    for a in arts:
        for k, v in extra.get(a["slug"], {}).items(): a.setdefault(k, v)
    # pagine articolo
    for a in arts:
        sez = a.get("sez", "cucina"); n = SEZ.get(sez, SEZ["cucina"]); h = a["html"]
        h = re.sub(r"<h2>(.*?)</h2>", lambda m: f'<h2 id="{re.sub(r"[^a-z0-9]+","-",re.sub(r"<[^>]+>","",m.group(1)).lower()).strip("-")[:40] or "sezione"}">{m.group(1)}</h2>', h)
        h = h.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
        h = re.sub(r'\s*<p class="nota-amz">.*?</p>', '', h, flags=re.S)   # una sola dichiarazione per pagina (in alto) + piè di pagina: niente ripetizioni sotto ogni bottone
        aff = bool(re.search(r'tag=bussolaacquis|awin1\.com|rel="sponsored', h))
        toc = "".join(f'<a href="#{i}">{re.sub(r"<[^>]+>","",t)}</a>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', h))
        punti = a.get("punti") or []
        # crescita (27/12): chi arriva da uno Short legge "In 30 secondi" e se ne va; il primo bottone prodotto era a metà pagina (43%).
        # Ripetiamo SOLO il primo bottone già presente nella guida (stesso link e stessa scritta) in fondo al riquadro.
        # crescita (30/12): un solo bottone non basta quando la guida consiglia tipi diversi (pizza: lo Short dice "serve la spirale",
        # il bottone in alto portava alle planetarie). Mettiamo fino a 3 bottoni DIVERSI già presenti nella guida, nello stesso ordine.
        _bs = []
        for _m in re.finditer(r'<a class="btn-amz" href="([^"]+)"[^>]*>(.*?)</a>', h, flags=re.S):
            if _m.group(1) not in [x[0] for x in _bs]: _bs.append((_m.group(1), _m.group(2)))
        _bs = _bs[:3]
        _cta = (('<p class="key-sc">Scegli il tipo che fa per te:</p>' if len(_bs) > 1 else '') + '<p class="key-cta">' + "".join(f'<a class="btn-amz" href="{u}" target="_blank" rel="sponsored nofollow noopener">{t}</a>' for u, t in _bs) + '</p>') if _bs else ""
        # crescita-36 (1/1/2027): 11 visite su 15 vedono i bottoni ma quasi tutti escono entro 10 secondi e nessuno clicca:
        # i bottoni dicevano solo "Vedi X su Amazon" e non per CHI è ciascun tipo. Se _extra.json ha "scelte" (una riga per bottone,
        # stesso ordine), sopra ogni bottone compare per chi è: chi arriva dallo Short capisce subito quale toccare.
        _sc = a.get("scelte") or []
        if _bs and len(_sc) >= len(_bs) > 1:
            _cta = '<p class="key-sc">Qual è il tuo caso?</p><p class="key-cta">' + "".join(f'<span class="key-op"><small class="key-per">{E(_sc[i])}</small><a class="btn-amz" href="{u}" target="_blank" rel="sponsored nofollow noopener">{t}</a></span>' for i, (u, t) in enumerate(_bs)) + '</p>'
        # crescita (1/1/2027): su telefono la prima schermata mostrava solo titolo, sottotitolo e righe di servizio: 0 clic Amazon su ~90 visite.
        # Se c'è il riquadro "In 30 secondi", su telefono il sottotitolo passa SOTTO il riquadro (lead-m) e la testata si compatta (stile.css),
        # così risposta e primo bottone stanno nella prima schermata. Su computer non cambia nulla. Le righe su link affiliati e IA restano sopra.
        pk = f'<aside class="key"><h2>In 30 secondi</h2><ul>{"".join(f"<li>{E(p)}</li>" for p in punti)}</ul>{_cta}</aside>' if punti else ""
        rel = correlate(a, arts, 6)
        mins = max(2, round(words(a["html"]) / 220))
        url = f"{URL}/{a['slug']}.html"
        share = f'''<div class="share"><span>Condividi</span><a href="https://wa.me/?text={E(a["titolo"])}%20{url}" rel="noopener" aria-label="WhatsApp">{ICON["wa"]}</a><a href="https://t.me/share/url?url={url}" rel="noopener" aria-label="Telegram">{ICON["tg"]}</a><a href="https://pinterest.com/pin/create/button/?url={url}" rel="noopener" aria-label="Pinterest">{ICON["pin"]}</a><button data-copia="{url}" aria-label="Copia link">{ICON["link"]}</button></div>'''
        body = f'''<article class="art" style="--c:{n[2]};--b:{n[3]}">
<header class="ah"><div class="wrap ahg"><div><p class="crumb"><a href="index.html">Home</a> / <a href="{sez}.html">{n[0]}</a></p><h1>{E(a["titolo"])}</h1><p class="lead{' lead-d' if pk else ''}">{E(a["desc"])}</p>
<p class="meta"><span>Aggiornata il {data_it(DT[a["slug"]]["mod"])}</span><span>{mins} min di lettura</span>{'<span class="aff"><a href="affiliazione.html">Contiene link affiliati</a></span>' if aff else ''}<span class="ia"><a href="chi-siamo.html">Testo preparato con l'aiuto dell'IA e controllato</a></span>{'<a href="#quiz">Fai il test</a>' if a.get("quiz") else ''}</p></div><div class="ahi">{illu(sez, 260) if not a.get("img") else cover(a) + '<p class="ia-img" style="font-size:.75rem;opacity:.75;margin:.35rem 0 0;text-align:center">' + didascalia_img(a) + '</p>'}</div></div></header>
<div class="wrap ag"><aside class="toc"><p>In questa guida</p>{toc}{'<a href="#quiz">Test: quale fa per te</a>' if a.get("quiz") else ''}{'<a href="#faq">Domande frequenti</a>' if a.get("faq") else ''}{share}</aside>
<div class="ac">{pk}{f'<p class="lead lead-m">{E(a["desc"])}</p>' if pk else ''}<div class="prose">{h}</div>{quiz_html(a.get("quiz"))}{faq_html(a.get("faq"))}
<aside class="tgbox"><div><p class="tgt">Ti è stata utile questa guida?</p><p>Sul nostro canale Telegram trovi una guida nuova ogni giorno per scegliere meglio e risparmiare in casa. Niente spam, ti togli quando vuoi.</p></div><a class="btn tg" href="{TG}" rel="noopener">{ICON["tg"]} Segui il canale Telegram</a></aside>
<p class="nota">Questa guida si basa sulle schede tecniche dei produttori e sulle esperienze pubblicate dagli utenti. Non riportiamo prezzi perché cambiano spesso: controlla sempre quello attuale.</p>{share}</div></div>
<section class="wrap rel"><h2>Altre guide che potrebbero servirti</h2><div class="grid">{"".join(card(x) for x in rel)}</div></section></article>'''
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a["titolo"], "description": a["desc"], "datePublished": DT[a["slug"]]["pub"], "dateModified": DT[a["slug"]]["mod"], "inLanguage": "it-IT", "author": {"@type": "Organization", "name": SITE}, "publisher": {"@type": "Organization", "name": SITE}, "mainEntityOfPage": url}]
        if a.get("faq"): ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": x["a"]}} for x in a["faq"]]})
        page(f'{a["slug"]}.html', f'{a.get("titolo_seo") or a["titolo"]} | {SITE}', a.get("desc_seo") or a["desc"], body, sez, ld)  # crescita-39: descrizione per Google da _extra.json  # crescita-34: titolo corto per Google da _extra.json
    # sezioni
    for k, (nome, d, c, b) in SEZ.items():
        lst = [x for x in arts if x.get("sez") == k]
        body = f'''<section class="sh" style="--c:{c};--b:{b}"><div class="wrap shg"><div><p class="crumb"><a href="index.html">Home</a> / {nome}</p><h1>{nome}</h1><p class="lead">{d}</p><p class="meta"><span>{len(lst)} guide</span><span>Aggiornata il {data_it(max([DT[x["slug"]]["mod"] for x in lst] or [OGGI.isoformat()]))}</span></p></div><div>{illu(k, 280)}</div></div></section>
<section class="wrap"><div class="grid">{"".join(card(x) for x in lst) or "<p>Nuove guide in arrivo.</p>"}</div></section>'''
        page(f"{k}.html", f"{nome}: guide all'acquisto | {SITE}", d, body, k)
    # home
    sez_cards = "".join(f'''<a class="sc" href="{k}.html" style="--c:{v[2]};--b:{v[3]}"><div class="sci">{illu(k, 140)}</div><div><h3>{v[0]}</h3><p>{v[1]}</p><span class="meta">{len([x for x in arts if x.get("sez") == k])} guide →</span></div></a>''' for k, v in SEZ.items())
    # crescita (26/12): la home è l'unica pagina indicizzata; le guide erano a 2 clic e Google non le scopriva ("URL sconosciuto").
    # Ora la home linka le guide più cercate del momento e, in fondo, tutte le guide per sezione.
    _per_slug = {x["slug"]: x for x in arts}
    _cerc = [_per_slug[k] for k in PIU_CERCATE if k in _per_slug]
    piu_cercate = (f'<section class="wrap"><div class="sec-h"><h2>Le guide più cercate adesso</h2></div><div class="grid mini">' + "".join(f'<a href="{E(x["slug"])}.html">{E(x["titolo"])}</a>' for x in _cerc) + '</div></section>') if _cerc else ""
    piu_cercate += '<section class="wrap"><div class="sec-h"><h2>Tutte le guide</h2></div>' + "".join(f'<h3>{v[0]}</h3><div class="grid mini">' + "".join(f'<a href="{E(x["slug"])}.html">{E(x["titolo"])}</a>' for x in sorted([y for y in arts if y.get("sez") == k], key=lambda y: y["titolo"].lower())) + '</div>' for k, v in SEZ.items()) + '</section>'
    _dv = []
    for _voce in DAI_VIDEO:
        _hook, _sl = _voce[0], _voce[1]
        _x = _per_slug.get(_sl)
        if not _x: continue
        _tutti = list(re.finditer(r'<a class="btn-amz" href="([^"]+)"[^>]*>(.*?)</a>', _x["html"], flags=re.S))
        # terzo campo facoltativo: parola del bottone che dà la stessa risposta dello Short (es. "sonde")
        _bb = next((m for m in _tutti if len(_voce) > 2 and _voce[2].lower() in m.group(2).lower()), _tutti[0] if _tutti else None)
        _dv.append(f'<div class="dvc"><p class="dvh">{E(_hook)}</p><a class="dvg" href="{E(_sl)}.html">{E(_x["titolo"])} →</a>' + (f'<a class="btn-amz" href="{_bb.group(1)}" target="_blank" rel="sponsored nofollow noopener">{_bb.group(2)}</a>' if _bb else "") + '</div>')
    dai_video = (f'<section class="wrap dv" id="video"><div class="sec-h"><h2>Hai visto un nostro video? Ecco la sua guida</h2></div><p class="dvn">Cerca la scritta che hai visto nel video: sotto trovi la guida completa e il prodotto consigliato. <a href="affiliazione.html">Contiene link affiliati</a>.</p><div class="dvs">' + "".join(_dv[:12]) + '</div></section>') if _dv else ""
    wiz = "".join(f'<button class="chip" data-w="{k}" style="--c:{v[2]}">{v[0]}</button>' for k, v in SEZ.items())
    body = f'''{dai_video}<section class="hero"><div class="wrap hg"><div><span class="pill">✦ {len(arts)} guide · aggiornate ogni giorno</span><h1>Compra meglio,<br><em>con meno dubbi.</em></h1>
<p class="lead">Guide all'acquisto chiare e indipendenti: cosa guardare davvero, cosa ignorare e quali errori evitare. Niente classifiche gonfiate, solo criteri che servono.</p>
<button class="sbar" id="bCerca2"><svg viewBox="0 0 24 24" width="22" height="22"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="m20 20-3.5-3.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>Cosa vuoi comprare?<kbd>/</kbd></button>
<div class="wiz"><p>Oppure parti da qui:</p>{wiz}</div><div id="wizr" class="grid mini"></div></div>
<div class="hv"><svg viewBox="0 0 300 300" class="bussola" aria-hidden="true"><defs><radialGradient id="g" cx=".5" cy=".4"><stop offset="0" stop-color="#21507f"/><stop offset="1" stop-color="#0f2742"/></radialGradient></defs><circle cx="150" cy="150" r="140" fill="url(#g)"/><circle cx="150" cy="150" r="112" fill="none" stroke="#f2b134" stroke-width="3" stroke-dasharray="2 10"/><circle cx="150" cy="150" r="96" fill="none" stroke="#ffffff22" stroke-width="2"/>
<text x="150" y="60" text-anchor="middle" fill="#f2b134" font-family="Outfit" font-weight="800" font-size="22">N</text><text x="150" y="254" text-anchor="middle" fill="#ffffff88" font-family="Outfit" font-size="18">S</text><text x="248" y="157" text-anchor="middle" fill="#ffffff88" font-family="Outfit" font-size="18">E</text><text x="52" y="157" text-anchor="middle" fill="#ffffff88" font-family="Outfit" font-size="18">O</text>
<g class="ago"><path d="M150 70l18 80-18 80-18-80z" fill="#f2b134"/><path d="M150 70l18 80h-36z" fill="#ffd36b"/></g><circle cx="150" cy="150" r="9" fill="#fff"/></svg>
<div class="fl f1">{illu("cucina", 90)}</div><div class="fl f2">{illu("pulizia", 90)}</div><div class="fl f3">{illu("casa-smart", 90)}</div></div></div></section>
<section class="wrap"><div class="sec-h"><h2>Le sezioni</h2></div><div class="scs">{sez_cards}</div></section>
<section class="wrap"><div class="sec-h"><h2>Ultime guide</h2></div><div class="grid">{card(arts[0], True) if arts else ""}{"".join(card(x) for x in arts[1:9])}</div></section>
{piu_cercate}<section class="wrap come"><h2>Come scriviamo le guide</h2><div class="steps"><div><b>1</b><h3>Partiamo da cosa ti serve</h3><p>Dall'uso reale, non dai numeri scritti in grande sulla scatola.</p></div><div><b>2</b><h3>Verifichiamo i dati</h3><p>Schede tecniche, manuali e fonti affidabili, controllati prima di pubblicare.</p></div><div><b>3</b><h3>Nessuna prova inventata</h3><p>Non pubblichiamo recensioni o test che non abbiamo fatto.</p></div></div></section>
<script type="application/json" id="wizdata">{json.dumps({k: [{"s": x["slug"], "t": x["titolo"]} for x in arts if x.get("sez") == k][:6] for k in SEZ}, ensure_ascii=False).replace("<", "\\u003c")}</script>'''
    page("index.html", f"{SITE}: guide all'acquisto chiare e indipendenti", "Guide all'acquisto per casa, cucina e tecnologia: come scegliere il prodotto giusto, cosa guardare nelle schede tecniche e quali errori evitare.", body, "", {"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": URL + "/", "inLanguage": "it-IT"})
    # pagine fisse
    fisse = {
     "chi-siamo.html": ("Chi siamo", "Chi c'è dietro Bussola Acquisti e come scriviamo le guide.", '<p>Bussola Acquisti è un progetto indipendente nato in Italia per aiutare chi deve comprare un prodotto per la casa o la tecnologia a capire cosa conta davvero.</p><h2>Come scriviamo le guide</h2><ul><li>Partiamo dalle schede tecniche ufficiali e dalle domande più frequenti di chi compra.</li><li>Confrontiamo le caratteristiche che fanno davvero la differenza nell\'uso quotidiano.</li><li>Usiamo strumenti di intelligenza artificiale come supporto alla ricerca e alla scrittura; ogni guida passa da una revisione di qualità prima della pubblicazione.</li><li>Le immagini delle guide sono illustrative: quasi tutte sono generate con l\'intelligenza artificiale, alcune sono foto con licenza libera senza marchi. Non sono foto dei prodotti in vendita.</li><li>Non pubblichiamo recensioni inventate né prove che non abbiamo fatto.</li></ul><h2>Come ci sosteniamo</h2><p>Il sito partecipa a programmi di affiliazione: i dettagli sono nella pagina <a href="affiliazione.html">Affiliazione</a>.</p>'),
     "affiliazione.html": ("Dichiarazione di affiliazione", "Come Bussola Acquisti usa i link di affiliazione.", '<p>Alcuni link presenti sul sito sono link di affiliazione: se acquisti dopo averli cliccati, Bussola Acquisti può ricevere una piccola commissione dal venditore. Il prezzo per te non cambia.</p><p>In qualità di Affiliato Amazon, Bussola Acquisti riceve un guadagno dagli acquisti idonei (dichiarazione attiva dall\'adesione al Programma Affiliazione Amazon). Il sito può partecipare anche ad altri programmi, ad esempio tramite network di affiliazione.</p><p>Le commissioni non influenzano i criteri delle nostre guide: indichiamo pregi e limiti di ogni tipologia di prodotto.</p>'),
     "privacy.html": ("Informativa sulla privacy", "Informativa sulla privacy di Bussola Acquisti.", f'<p>Ultimo aggiornamento: {DATE}.</p><h2>Dati raccolti</h2><p>Bussola Acquisti non ha moduli, account o newsletter e non raccoglie dati personali dei lettori. Il sito non usa pubblicità profilata. Per capire quali guide sono utili contiamo in forma anonima e aggregata le visite alle pagine, la provenienza generica (per esempio «da TikTok» o «da Google»), il tipo di schermo (telefono o computer), quanto tempo la pagina resta aperta, fin dove viene letta e i clic verso i negozi, sempre come totali senza distinguere le persone, con un contatore senza cookie (Abacus, abacus.jasoncameron.dev): non salviamo indirizzi IP, identificativi o altri dati personali. Come ogni server, il servizio riceve l\'indirizzo IP solo per limitare gli abusi. La preferenza per il tema chiaro o scuro resta salvata solo nel tuo browser.</p><h2>Hosting e caratteri</h2><p>Il sito è ospitato da GitHub Pages (GitHub, Inc.), che per ragioni di sicurezza può registrare l\'indirizzo IP dei visitatori. I caratteri tipografici sono ospitati direttamente sul sito: nessuna richiesta parte verso servizi esterni. Vedi la <a href="https://docs.github.com/it/site-policy/privacy-policies/github-general-privacy-statement" rel="nofollow">privacy di GitHub</a>.</p><h2>Link esterni</h2><p>Cliccando un link verso un negozio esterno si applica l\'informativa di quel sito, che può usare cookie propri.</p><h2>Titolare e contatti</h2><p>Titolare del trattamento: {TITOLARE}, P.IVA {PIVA}. Per qualsiasi richiesta sui dati personali scrivi a {mail_nascosta()}.</p>'),
     "note-legali.html": ("Note legali", "Informazioni sul gestore di Bussola Acquisti.", f'<p>Bussola Acquisti è un sito gestito da {TITOLARE}, P.IVA {PIVA}.</p><p>Contatti: {mail_nascosta()}</p><p>I contenuti del sito hanno scopo informativo. Alcuni link sono di affiliazione: vedi la <a href="affiliazione.html">dichiarazione di affiliazione</a>.</p>'),
     "cookie.html": ("Cookie policy", "Cookie policy di Bussola Acquisti.", '<p>Bussola Acquisti non installa cookie di profilazione né cookie di statistica, quindi non è necessario alcun banner di consenso. La scelta del tema chiaro o scuro viene ricordata con una memoria locale del browser, che non viene trasmessa a nessuno.</p><p>I siti esterni raggiungibili tramite i nostri link possono usare cookie propri, regolati dalle loro informative.</p>'),
    }
    for fn, (t, d, c) in fisse.items():
        page(fn, f"{t} | {SITE}", d, f'<section class="sh"><div class="wrap"><h1>{t}</h1></div></section><div class="wrap"><div class="prose solo">{c}</div></div>')
    completa_brevi({a["slug"] for a in arts})
    scrivi_brevi({a["slug"] for a in arts})
    scrivi_404({a["slug"] for a in arts})
    # indice ricerca, sitemap, robots
    json.dump([{"s": a["slug"], "t": a["titolo"], "d": a["desc"], "z": SEZ.get(a.get("sez"), ("",))[0], "k": " ".join(a.get("punti") or [])} for a in arts], open("cerca.json", "w", encoding="utf-8"), ensure_ascii=False)
    LM = {f'{a["slug"]}.html': DT[a["slug"]]["mod"] for a in arts}
    for k in SEZ: LM[f"{k}.html"] = max([DT[a["slug"]]["mod"] for a in arts if a.get("sez", "cucina") == k] or [OGGI.isoformat()])
    LM_MAX = max(LM.values())   # home e pagine fisse: data della guida modificata piu' di recente
    files = ["index.html"] + [f"{k}.html" for k in SEZ] + [f'{a["slug"]}.html' for a in arts] + [f for f in fisse if f not in NOINDEX]
    open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f'<url><loc>{URL}/{"" if f == "index.html" else f}</loc><lastmod>{LM.get(f, LM_MAX)}</lastmod></url>' for f in files) + "</urlset>\n")
    open("sitemap.txt", "w").write("".join(f'{URL}/{"" if f == "index.html" else f}\n' for f in files))   # seconda sitemap in testo semplice: Google non riusciva a leggere quella XML
    open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\nSitemap: {URL}/sitemap.txt\n")
    print(len(files), "pagine generate")

if __name__ == "__main__": main()
