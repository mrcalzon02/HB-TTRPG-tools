import random
import json
from pathlib import Path

# Replace these illustrative inventories with the actual in-game inventory.
STYLES = ['Elegant', 'Regal', 'Romantic', 'Modest', 'Ornate', 'Dramatic']
FABRICS = ['Silk', 'Velvet', 'Cotton', 'Linen']
COLOURS = ['Blue', 'Red', 'Green', 'White', 'Black', 'Gold']
POOLS = [FABRICS, FABRICS, COLOURS, COLOURS, ['Lace', 'Decorative trim'], ['Ruby', 'Sapphire', 'Emerald'], ['Tassels', 'Fringe'], ['Embroidery'], ['Long sleeves', 'Train'], FABRICS + ['Lace', 'Tassels', 'Fringe', 'Embroidery', 'Train', 'Long sleeves']]
CATEGORIES = ['Primary fabric','Secondary fabric','Primary colour','Secondary colour','Lace or trim','Gemstones','Tassels or fringe','Embroidery','Garment component','Prohibited component']

def generate():
    a,b = random.randint(1,6),random.randint(1,6)
    styles = {s:random.randint(50,80) for s in random.sample(STYLES,[1,2,2,3,3,4][a-1])}
    extras = {}
    for _ in range([0,1,1,2,2,3][b-1]):
        candidates = [(i,v) for i,pool in enumerate(POOLS) if CATEGORIES[i] not in extras for v in pool if v not in extras.values()]
        if not candidates: raise ValueError('Insufficient compatible inventory')
        i,v = random.choice(candidates)
        extras[CATEGORIES[i]]=v
    return {'style_roll':a,'ancillary_roll':b,'minimum_scores':styles,'ancillary':extras}

if __name__ == '__main__':
    while True:
        print(json.dumps(generate(),indent=2))
        if input('Enter to roll again; q to quit: ').strip().lower() == 'q': break
