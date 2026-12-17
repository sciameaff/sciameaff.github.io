import json, html
SITE="Bussola Acquisti"; URL="https://sciameaff.github.io"; DATE="17 dicembre 2026"
SECTIONS=[("cucina","Cucina","Robot da cucina, frullatori e piccoli elettrodomestici: cosa conta davvero prima di comprare.","#c4572f"),
("pulizia","Pulizia di casa","Pulitori a vapore, lavatappeti e robot aspirapolvere: come scegliere senza farsi confondere dalle sigle.","#2f6fa8"),
("casa-smart","Casa smart","Videocamere, prese intelligenti e assistenti vocali: comodità e privacy, spiegate semplici.","#3c8a5a")]
NAV="".join(f'<a href="{s}.html">{n}</a>' for s,n,_,_ in SECTIONS)
DISC='<p class="disc">Bussola Acquisti partecipa a programmi di affiliazione: se acquisti tramite alcuni link potremmo ricevere una commissione, senza costi in più per te. <a href="affiliazione.html">Scopri di più</a>.</p>'
def page(fn,title,desc,body,canon=None):
    open(fn,"w").write(f'''<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{URL}/{'' if fn=='index.html' else fn}"><link rel="stylesheet" href="style.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='15' fill='%23163a5f'/%3E%3Cpath d='M16 5l4 11-4 11-4-11z' fill='%23f2b134'/%3E%3C/svg%3E">
</head><body>
<header><div class="wrap hd"><a class="logo" href="index.html"><svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="#163a5f"/><path d="M16 5l4 11-4 11-4-11z" fill="#f2b134"/><circle cx="16" cy="16" r="2" fill="#fff"/></svg>{SITE}</a><nav>{NAV}</nav></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap"><p><b>{SITE}</b> · guide all'acquisto indipendenti</p><p><a href="chi-siamo.html">Chi siamo</a> · <a href="affiliazione.html">Affiliazione</a> · <a href="privacy.html">Privacy</a> · <a href="cookie.html">Cookie</a></p></div></footer>
</body></html>''')
ARTS=json.load(open("_articoli.json"))
# section pages
for s,n,d,c in SECTIONS:
    arts=[a for a in ARTS if a["sez"]==s]
    lis="".join(f'<li><a href="{a["slug"]}.html"><b>{a["titolo"]}</b></a><br><span>{a["desc"]}</span></li>' for a in arts)
    page(f"{s}.html",f"{n}: guide all'acquisto | {SITE}",d,f'<section class="hero" style="--c:{c}"><h1>{n}</h1><p>{d}</p></section><h2>Le guide</h2><ul class="list">{lis}</ul><p class="muted">Nuove guide in arrivo ogni settimana.</p>')
# articles
for a in ARTS:
    sec=[x for x in SECTIONS if x[0]==a["sez"]][0]
    body=f'<p class="crumb"><a href="index.html">Home</a> › <a href="{sec[0]}.html">{sec[1]}</a></p><article><h1>{a["titolo"]}</h1><p class="muted">Aggiornato il {DATE}</p>{DISC}{a["html"]}<p class="muted">Questa guida si basa sulle schede tecniche dei produttori e sulle esperienze pubblicate dagli utenti. Non riportiamo prezzi perché cambiano spesso: controlla sempre quello attuale.</p></article>'
    page(f'{a["slug"]}.html',f'{a["titolo"]} | {SITE}',a["desc"],body)
# home
cards="".join(f'<a class="card" href="{s}.html" style="--c:{c}"><h3>{n}</h3><p>{d}</p></a>' for s,n,d,c in SECTIONS)
latest="".join(f'<li><a href="{a["slug"]}.html"><b>{a["titolo"]}</b></a><br><span>{a["desc"]}</span></li>' for a in ARTS)
page("index.html",f"{SITE}: guide all'acquisto chiare e indipendenti","Guide all'acquisto per casa, cucina e tecnologia: come scegliere il prodotto giusto, cosa guardare nelle schede tecniche e quali errori evitare.",
f'<section class="hero home"><h1>Compra meglio, con meno dubbi.</h1><p>Guide pratiche per scegliere il prodotto giusto: cosa guardare, cosa ignorare e quali errori evitare. Niente classifiche gonfiate, solo criteri chiari.</p></section><h2>Sezioni</h2><div class="cards">{cards}</div><h2>Ultime guide</h2><ul class="list">{latest}</ul>')
# static pages
page("chi-siamo.html",f"Chi siamo | {SITE}","Chi c'è dietro Bussola Acquisti e come scriviamo le guide.",
'<article><h1>Chi siamo</h1><p>Bussola Acquisti è un progetto indipendente nato in Italia per aiutare chi deve comprare un prodotto per la casa o la tecnologia a capire cosa conta davvero.</p><h2>Come scriviamo le guide</h2><ul><li>Partiamo dalle schede tecniche ufficiali e dalle domande più frequenti di chi compra.</li><li>Confrontiamo le caratteristiche che fanno davvero la differenza nell\'uso quotidiano.</li><li>Usiamo strumenti di intelligenza artificiale come supporto alla ricerca e alla scrittura; ogni guida viene rivista prima della pubblicazione.</li><li>Non pubblichiamo recensioni inventate né prove che non abbiamo fatto.</li></ul><h2>Come ci sosteniamo</h2><p>Il sito partecipa a programmi di affiliazione: i dettagli sono nella pagina <a href="affiliazione.html">Affiliazione</a>.</p></article>')
page("affiliazione.html",f"Dichiarazione di affiliazione | {SITE}","Come Bussola Acquisti usa i link di affiliazione.",
'<article><h1>Dichiarazione di affiliazione</h1><p>Alcuni link presenti sul sito sono link di affiliazione: se acquisti dopo averli cliccati, Bussola Acquisti può ricevere una piccola commissione dal venditore. Il prezzo per te non cambia.</p><p>In qualità di Affiliato Amazon, Bussola Acquisti riceve un guadagno dagli acquisti idonei (dichiarazione attiva dall\'adesione al Programma Affiliazione Amazon). Il sito può partecipare anche ad altri programmi, ad esempio tramite network di affiliazione.</p><p>Le commissioni non influenzano i criteri delle nostre guide: indichiamo pregi e limiti di ogni tipologia di prodotto.</p></article>')
page("privacy.html",f"Privacy | {SITE}","Informativa sulla privacy di Bussola Acquisti.",
'<article><h1>Informativa sulla privacy</h1><p>Ultimo aggiornamento: '+DATE+'.</p><h2>Dati raccolti</h2><p>Bussola Acquisti non ha moduli, account o newsletter e non raccoglie dati personali dei lettori. Il sito non usa strumenti di statistica né pubblicità profilata.</p><h2>Hosting</h2><p>Il sito è ospitato da GitHub Pages (GitHub, Inc.), che per ragioni di sicurezza può registrare l\'indirizzo IP dei visitatori. Per i dettagli vedi la <a href="https://docs.github.com/it/site-policy/privacy-policies/github-general-privacy-statement" rel="nofollow">privacy di GitHub</a>.</p><h2>Link esterni</h2><p>Cliccando un link verso un negozio esterno (ad esempio Amazon) si applica l\'informativa di quel sito, che può usare cookie propri.</p><h2>Titolare e contatti</h2><p>I dati del titolare e un indirizzo di contatto saranno pubblicati qui a breve.</p><p>Questa informativa verrà aggiornata se il sito inizierà a raccogliere dati (ad esempio con una newsletter).</p></article>')
page("cookie.html",f"Cookie | {SITE}","Cookie policy di Bussola Acquisti.",
'<article><h1>Cookie policy</h1><p>Bussola Acquisti non installa cookie di profilazione né cookie di statistica. Non è quindi necessario alcun banner di consenso.</p><p>I siti esterni raggiungibili tramite i nostri link (ad esempio i negozi online) possono usare cookie propri, regolati dalle loro informative.</p></article>')
# sitemap/robots
files=["index.html"]+[f"{s}.html" for s,*_ in SECTIONS]+[f'{a["slug"]}.html' for a in ARTS]+["chi-siamo.html","affiliazione.html","privacy.html","cookie.html"]
open("sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f'<url><loc>{URL}/{"" if f=="index.html" else f}</loc><lastmod>2026-12-17</lastmod></url>' for f in files)+'</urlset>\n')
open("robots.txt","w").write(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n")
print(len(files),"pagine")
