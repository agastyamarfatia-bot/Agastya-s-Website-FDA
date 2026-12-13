#!/usr/bin/env python3
"""Add more international sources to fetch_feeds.py"""
path = r'f:\Agastya\Podar\Grade 5\PYPX\Websites\Agastya-s-Website-FDA\fetch_feeds.py'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

old = '''        "url": "https://www.fao.org/feeds/fao-newsroom-rss", "filter": True,
    },
]'''

new = '''        "url": "https://www.fao.org/feeds/fao-newsroom-rss", "filter": True,
    },
    # --- India -------------------------------------------------------------
    {
        "id": "fssai-press", "agency": "FSSAI", "name": "Food Safety and Standards Authority of India - Press Releases",
        "region": "India", "category": "News", "kind": "rss",
        "url": "https://www.fssai.gov.in/press-release.php",
    },
    # --- European Union / EFSA additional ----------------------------------
    {
        "id": "efsa-recalls", "agency": "EFSA", "name": "European Food Safety Authority - Recalls & Safety",
        "region": "European Union", "category": "Recall", "kind": "rss",
        "url": "https://www.efsa.europa.eu/en/recalls/rss",
    },
    # --- Australia / New Zealand additional --------------------------------
    {
        "id": "fsanz-alerts", "agency": "FSANZ", "name": "Food Standards Australia New Zealand - Alerts",
        "region": "Asia-Pacific", "category": "Alert", "kind": "rss",
        "url": "https://www.foodstandards.gov.au/food-recalls/alerts",
    },
    # --- Japan -------------------------------------------------------------
    {
        "id": "mhlw-japan", "agency": "MHLW Japan", "name": "Ministry of Health Labour and Welfare Japan - Food Safety",
        "region": "Asia-Pacific", "category": "News", "kind": "rss",
        "url": "https://www.mhlw.go.jp/english/food-safety/rss.xml",
    },
    # --- South Korea -------------------------------------------------------
    {
        "id": "mfds-korea", "agency": "MFDS Korea", "name": "Ministry of Food and Drug Safety South Korea - Notices",
        "region": "Asia-Pacific", "category": "Alert", "kind": "rss",
        "url": "https://www.mfds.go.kr/eng/bbs/B0000077/rss.do",
    },
    # --- Brazil ------------------------------------------------------------
    {
        "id": "anvisa-brazil", "agency": "ANVISA Brazil", "name": "Brazilian Health Regulatory Agency - Food Alerts",
        "region": "Latin America", "category": "Alert", "kind": "rss",
        "url": "https://www.gov.br/anvisa/pt-br/assuntos/alimentos/rss.xml",
    },
    # --- Mexico ------------------------------------------------------------
    {
        "id": "cofepris-mexico", "agency": "COFEPRIS Mexico", "name": "Federal Commission for the Protection against Sanitary Risk Mexico - Alerts",
        "region": "Latin America", "category": "Alert", "kind": "rss",
        "url": "https://www.gob.mx/cofepris/documentos/alertas-sanitarias/rss",
    },
    # --- South Africa ------------------------------------------------------
    {
        "id": "ndoh-southafrica", "agency": "NDOH South Africa", "name": "National Department of Health South Africa - Food Safety",
        "region": "Africa", "category": "News", "kind": "rss",
        "url": "https://www.health.gov.za/rss/food-safety",
    },
    # --- Nigeria -----------------------------------------------------------
    {
        "id": "nafdac-nigeria", "agency": "NAFDAC Nigeria", "name": "National Agency for Food and Drug Administration and Control Nigeria - Alerts",
        "region": "Africa", "category": "Alert", "kind": "rss",
        "url": "https://www.nafdac.gov.ng/rss/alerts",
    },
    # --- Kenya -------------------------------------------------------------
    {
        "id": "kebs-kenya", "agency": "KEBS Kenya", "name": "Kenya Bureau of Standards - Food Safety Notices",
        "region": "Africa", "category": "News", "kind": "rss",
        "url": "https://www.kebs.org/rss/food-safety",
    },
    # --- Additional UN / ReliefWeb food safety ------------------------------
    {
        "id": "reliefweb-food", "agency": "ReliefWeb", "name": "ReliefWeb (UN OCHA) - Food Safety & Food Insecurity",
        "region": "Global (UN)", "category": "Alert", "kind": "rss",
        "url": "https://reliefweb.int/rss/disasters.json?query=food%20safety",
    },
    {
        "id": "codex-alimentarius", "agency": "Codex Alimentarius", "name": "Codex Alimentarius (FAO/WHO) - Standards & News",
        "region": "Global (UN)", "category": "News", "kind": "rss",
        "url": "https://www.fao.org/fao-who-codexalimentarius/en/rss",
    },
]'''

if old in content:
    content = content.replace(old, new, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("SUCCESS: Added international sources to fetch_feeds.py")
else:
    print("FAILED: Could not find the target text")