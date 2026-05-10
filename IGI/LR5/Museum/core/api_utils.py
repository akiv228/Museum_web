import requests
import random
from decimal import Decimal
from django.core.cache import cache

def get_exchange_rates():
    rates = cache.get('nbrb_rates')
    if not rates:
        try:
            # 431 - USD, 451 - EUR 
            usd_res = requests.get("https://api.nbrb.by/exrates/rates/431", timeout=5).json()
            eur_res = requests.get("https://api.nbrb.by/exrates/rates/451", timeout=5).json()
            rates = {
                'USD': Decimal(str(usd_res.get('Cur_OfficialRate', 3.2))),
                'EUR': Decimal(str(eur_res.get('Cur_OfficialRate', 3.5)))
            }
            # cохраняем в кэш на 12 часов 
            cache.set('nbrb_rates', rates, 43200)
        except Exception:
            rates = {'USD': Decimal('3.20'), 'EUR': Decimal('3.50')}
    return rates


def get_met_masterpiece():
    art = cache.get('met_art')
    if not art:
        try:
            search_url = "https://collectionapi.metmuseum.org/public/collection/v1/search?hasImages=true&isHighlight=true&q=paintings"
            search_res = requests.get(search_url, timeout=5).json()
            valid_ids = search_res.get('objectIDs', [])
            
            if valid_ids:
                art_id = random.choice(valid_ids[:50])
                art_res = requests.get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{art_id}", timeout=5).json()
                
                art = {
                    'title': art_res.get('title', 'Шедевр'),
                    'artist': art_res.get('artistDisplayName', 'Неизвестный автор'),
                    'image': art_res.get('primaryImageSmall'),
                    'date': art_res.get('objectDate', 'Неизвестно'),
                    'url': art_res.get('objectURL')
                }
                cache.set('met_art', art, 43200)
        except Exception:
            art = None
    return art