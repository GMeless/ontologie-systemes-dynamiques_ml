# ============================================================
# JOUR 1 — RDF + SPARQL appliqué aux systèmes mécaniques
# Thèse ISAE-Supméca — Ontologies & Jumeaux Numériques
# Auteur : GNAGNE MELESS MOHAMED
# ============================================================

from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL, XSD

# ── Namespaces ───────────────────────────────────────────────
MEX    = Namespace("http://mecanique-industrielle.org/ontologie#")
SENSOR = Namespace("http://www.w3.org/ns/sosa/")

# ── Graphe ───────────────────────────────────────────────────
g = Graph()
g.bind("mex", MEX)
g.bind("sosa", SENSOR)
g.bind("rdfs", RDFS)
g.bind("owl", OWL)

# ── Classes ──────────────────────────────────────────────────
classes = {
    "Machine": "Une machine industrielle",
    "Moteur": "Un moteur électrique ou thermique",
    "Roulement": "Un roulement mécanique",
    "Capteur": "Un capteur de mesure",
    "Accelerometre": "Capteur de vibrations",
    "Signal": "Un signal de mesure brut",
    "DefautMecanique": "Un défaut détecté sur un composant",
}
for nom, desc in classes.items():
    g.add((MEX[nom], RDF.type,     OWL.Class))
    g.add((MEX[nom], RDFS.label,   Literal(nom, lang="fr")))
    g.add((MEX[nom], RDFS.comment, Literal(desc, lang="fr")))

g.add((MEX["Moteur"],        RDFS.subClassOf, MEX["Machine"]))
g.add((MEX["Accelerometre"], RDFS.subClassOf, MEX["Capteur"]))

# ── Propriétés objet ─────────────────────────────────────────
proprietes = {
    "possedeCapteur":  ("Machine",   "Capteur"),
    "estPartDe":       ("Roulement", "Machine"),
    "produitSignal":   ("Capteur",   "Signal"),
    "indiqueDéfaut":   ("Signal",    "DefautMecanique"),
}
for prop, (dom, rng) in proprietes.items():
    g.add((MEX[prop], RDF.type,    OWL.ObjectProperty))
    g.add((MEX[prop], RDFS.domain, MEX[dom]))
    g.add((MEX[prop], RDFS.range,  MEX[rng]))

# ── DataProperties ───────────────────────────────────────────
g.add((MEX["aFrequenceHz"],  RDF.type, OWL.DatatypeProperty))
g.add((MEX["aFrequenceHz"],  RDFS.domain, MEX["Signal"]))
g.add((MEX["aFrequenceHz"],  RDFS.range,  XSD.float))

# ── Individus ────────────────────────────────────────────────
individus = [
    (MEX["Moteur_M1"],    MEX["Moteur"],       "Moteur principal ligne A"),
    (MEX["Moteur_M2"],    MEX["Moteur"],       "Moteur auxiliaire ligne B"),
    (MEX["Roulement_R1"], MEX["Roulement"],   "Roulement avant moteur M1"),
    (MEX["Roulement_R2"], MEX["Roulement"],   "Roulement arrière moteur M1"),
    (MEX["Capteur_ACC1"], MEX["Accelerometre"],"Accéléromètre axe X"),
    (MEX["Capteur_ACC2"], MEX["Accelerometre"],"Accéléromètre axe Y"),
    (MEX["Signal_S1"],    MEX["Signal"],       "Signal normal 120 Hz"),
    (MEX["Signal_S2"],    MEX["Signal"],       "Signal défaut 440 Hz"),
    (MEX["Signal_S3"],    MEX["Signal"],       "Signal haute fréquence 880 Hz"),
    (MEX["Defaut_D1"],    MEX["DefautMecanique"],"Défaut piste intérieure roulement"),
]
for uri, type_uri, label in individus:
    g.add((uri, RDF.type,   type_uri))
    g.add((uri, RDFS.label, Literal(label, lang="fr")))

# ── Triplets de relations ─────────────────────────────────────
g.add((MEX["Moteur_M1"],    MEX["possedeCapteur"], MEX["Capteur_ACC1"]))
g.add((MEX["Moteur_M1"],    MEX["possedeCapteur"], MEX["Capteur_ACC2"]))
g.add((MEX["Roulement_R1"], MEX["estPartDe"],      MEX["Moteur_M1"]))
g.add((MEX["Roulement_R2"], MEX["estPartDe"],      MEX["Moteur_M1"]))
g.add((MEX["Capteur_ACC1"], MEX["produitSignal"],  MEX["Signal_S1"]))
g.add((MEX["Capteur_ACC1"], MEX["produitSignal"],  MEX["Signal_S2"]))
g.add((MEX["Capteur_ACC2"], MEX["produitSignal"],  MEX["Signal_S3"]))
g.add((MEX["Signal_S2"],    MEX["indiqueDéfaut"],  MEX["Defaut_D1"]))

# ── Valeurs numériques ────────────────────────────────────────
g.add((MEX["Signal_S1"], MEX["aFrequenceHz"], Literal(120.0, datatype=XSD.float)))
g.add((MEX["Signal_S2"], MEX["aFrequenceHz"], Literal(440.0, datatype=XSD.float)))
g.add((MEX["Signal_S3"], MEX["aFrequenceHz"], Literal(880.0, datatype=XSD.float)))

# ── Sauvegarder en Turtle ─────────────────────────────────────
g.serialize("systeme_mecanique.ttl", format="turtle")
print(f"Graphe sauvegardé : {len(g)} triplets → systeme_mecanique.ttl")

# ── 5 Requêtes SPARQL ────────────────────────────────────────
PREFIX = "PREFIX mex: <http://mecanique-industrielle.org/ontologie#>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n"

print("\n[Q1] Capteurs du Moteur_M1 :")
for r in g.query(PREFIX + "SELECT ?c ?l WHERE { mex:Moteur_M1 mex:possedeCapteur ?c . ?c rdfs:label ?l }"):
    print(f"  {r.c.split('#')[1]} ({r.l})")

print("\n[Q2] Signaux fréquence > 200 Hz :")
for r in g.query(PREFIX + "PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\nSELECT ?s ?f WHERE { ?s mex:aFrequenceHz ?f . FILTER(?f > 200.0) } ORDER BY DESC(?f)"):
    print(f"  {r.s.split('#')[1]} → {float(r.f):.0f} Hz")

print("\n[Q3] Signaux indiquant un défaut :")
for r in g.query(PREFIX + "SELECT ?s ?d WHERE { ?s mex:indiqueDéfaut ?d }"):
    print(f"  {r.s.split('#')[1]} → {r.d.split('#')[1]}")

print("\n[Q4] Roulements et leurs machines :")
for r in g.query(PREFIX + "SELECT ?r ?m WHERE { ?r rdf:type mex:Roulement . ?r mex:estPartDe ?m }"):
    print(f"  {r.r.split('#')[1]} → {r.m.split('#')[1]}")

print("\n[Q5] Chemin Moteur → Capteur → Signal → Hz :")
for r in g.query(PREFIX + "SELECT ?m ?c ?s ?f WHERE { ?m mex:possedeCapteur ?c . ?c mex:produitSignal ?s . ?s mex:aFrequenceHz ?f } ORDER BY ?f"):
    print(f"  {r.m.split('#')[1]} → {r.c.split('#')[1]} → {r.s.split('#')[1]} [{float(r.f):.0f} Hz]")
