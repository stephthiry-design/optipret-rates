import json
import re
from datetime import datetime
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def extract_lowest_rate(url, default_rate):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            text = soup.get_text(" ", strip=True)
            matches = re.findall(r'(\d+[.,]\d{2})\s*%', text)
            valid_rates = list()
            for m in matches:
                val = float(m.replace(',', '.'))
                if 0.50 <= val <= 9.50:
                    valid_rates.append(val)
            if valid_rates:
                return min(valid_rates)
    except Exception as e:
        print("Erreur scraping:", url, e)
    return default_rate

def main():
    rate_cetelem = extract_lowest_rate("https://cetelem.fr", 2.00)
    rate_cofidis = extract_lowest_rate("https://cofidis.fr", 2.50)
    rate_bourso = extract_lowest_rate("https://boursobank.com", 4.90)
    rate_barometre = extract_lowest_rate("https://empruntis.com", 5.20)

    output = {
        "updated_at": datetime.now().strftime("%d/%m/%Y"),
        "offers": [
            {
                "id": "cetelem",
                "name": "Cetelem",
                "label": "Offre Promo 12m",
                "rate": rate_cetelem,
                "months": 12,
                "insuranceRate": 0.0005
            },
            {
                "id": "cofidis",
                "name": "Cofidis",
                "label": "Promo 12m",
                "rate": rate_cofidis,
                "months": 12,
                "insuranceRate": 0.0005
            },
            {
                "id": "bourso",
                "name": "BoursoBank",
                "label": "Prêt Perso",
                "rate": rate_bourso,
                "months": 36,
                "insuranceRate": 0.0004
            },
            {
                "id": "sg",
                "name": "SG / Marché",
                "label": "Baromètre 36m",
                "rate": rate_barometre,
                "months": 36,
                "insuranceRate": 0.0006
            }
        ]
    }

    with open("taux.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print("Fichier taux.json généré avec succès :", output)

if __name__ == "__main__":
    main()
