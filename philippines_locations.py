"""
Philippines Provinces and Cities Data
"""

PHILIPPINES_LOCATIONS = {
    "Metro Manila": [
        "Caloocan", "Las Piñas", "Makati", "Malabon", "Mandaluyong", "Manila",
        "Marikina", "Muntinlupa", "Navotas", "Parañaque", "Pasay", "Pasig",
        "Quezon City", "San Juan", "Taguig", "Valenzuela"
    ],
    "Cavite": [
        "Alfonso", "Amadeo", "Bacoor", "Carmona", "Cavite City", "Dasmariñas",
        "General Mariano Alvarez", "General Trias", "Imus", "Indang", "Kawit",
        "Magallanes", "Maragondon", "Mendez", "Naic", "Noveleta", "Rosario",
        "Silang", "Tagaytay", "Tanza", "Ternate", "Trece Martires"
    ],
    "Laguna": [
        "Alaminos", "Bay", "Biñan", "Cabuyao", "Calamba", "Calauan", "Cavinti",
        "Famy", "Kalayaan", "Liliw", "Los Baños", "Luisiana", "Lumban", "Mabitac",
        "Magdalena", "Majayjay", "Nagcarlan", "Paete", "Pagsanjan", "Pakil",
        "Pangil", "Pila", "Rizal", "San Pablo", "San Pedro", "Santa Cruz",
        "Santa Maria", "Santa Rosa", "Siniloan", "Victoria"
    ],
    "Rizal": [
        "Angono", "Antipolo", "Baras", "Binangonan", "Cainta", "Cardona",
        "Jalajala", "Morong", "Pililla", "Rodriguez", "San Mateo", "Tanay", "Taytay", "Teresa"
    ],
    "Bulacan": [
        "Angat", "Balagtas", "Baliuag", "Bocaue", "Bulakan", "Bustos",
        "Calumpit", "Doña Remedios Trinidad", "Guiguinto", "Hagonoy", "Malolos",
        "Marilao", "Meycauayan", "Norzagaray", "Obando", "Pandi", "Paombong",
        "Plaridel", "Pulilan", "San Ildefonso", "San Jose del Monte", "San Miguel",
        "San Rafael", "Santa Maria"
    ],
    "Pampanga": [
        "Angeles", "Apalit", "Arayat", "Bacolor", "Candaba", "Floridablanca",
        "Guagua", "Lubao", "Mabalacat", "Macabebe", "Magalang", "Masantol",
        "Mexico", "Minalin", "Porac", "San Fernando", "San Luis", "San Simon",
        "Santa Ana", "Santa Rita", "Santo Tomas", "Sasmuan"
    ],
    "Batangas": [
        "Agoncillo", "Alitagtag", "Balayan", "Balete", "Batangas City", "Bauan",
        "Calaca", "Calatagan", "Cuenca", "Ibaan", "Laurel", "Lemery", "Lian",
        "Lipa", "Lobo", "Mabini", "Malvar", "Mataas na Kahoy", "Nasugbu",
        "Padre Garcia", "Rosario", "San Jose", "San Juan", "San Luis",
        "San Nicolas", "San Pascual", "Santa Teresita", "Santo Tomas",
        "Taal", "Talisay", "Tanauan", "Taysan", "Tingloy", "Tuy"
    ],
    "Quezon": [
        "Agdangan", "Alabat", "Atimonan", "Buenavista", "Burdeos", "Calauag",
        "Candelaria", "Catanauan", "Dolores", "General Luna", "General Nakar",
        "Guinayangan", "Gumaca", "Infanta", "Jomalig", "Lopez", "Lucban",
        "Lucena", "Macalelon", "Mauban", "Mulanay", "Padre Burgos", "Pagbilao",
        "Panukulan", "Patnanungan", "Perez", "Pitogo", "Plaridel", "Polillo",
        "Quezon", "Real", "Sampaloc", "San Andres", "San Antonio", "San Francisco",
        "San Narciso", "Sariaya", "Tagkawayan", "Tayabas", "Tiaong", "Unisan"
    ],
    "Cebu": [
        "Alcantara", "Alcoy", "Alegria", "Aloguinsan", "Argao", "Asturias",
        "Badian", "Balamban", "Bantayan", "Barili", "Bogo", "Boljoon",
        "Borbon", "Carcar", "Carmen", "Catmon", "Cebu City", "Compostela",
        "Consolacion", "Cordova", "Daanbantayan", "Dalaguete", "Danao",
        "Dumanjug", "Ginatilan", "Lapu-Lapu", "Liloan", "Madridejos",
        "Malabuyoc", "Mandaue", "Medellin", "Minglanilla", "Moalboal",
        "Naga", "Oslob", "Pilar", "Pinamungajan", "Poro", "Ronda",
        "Samboan", "San Fernando", "San Francisco", "San Remigio",
        "Santa Fe", "Santander", "Sibonga", "Sogod", "Tabogon",
        "Tabuelan", "Talisay", "Toledo", "Tuburan", "Tudela"
    ],
    "Davao del Sur": [
        "Bansalan", "Davao City", "Digos", "Hagonoy", "Kiblawan", "Magsaysay",
        "Malalag", "Matanao", "Padada", "Santa Cruz", "Sulop"
    ],
    "Iloilo": [
        "Ajuy", "Alimodian", "Anilao", "Badiangan", "Balasan", "Banate",
        "Barotac Nuevo", "Barotac Viejo", "Batad", "Bingawan", "Cabatuan",
        "Calinog", "Carles", "Concepcion", "Dingle", "Dueñas", "Dumangas",
        "Estancia", "Guimbal", "Igbaras", "Iloilo City", "Janiuay", "Lambunao",
        "Leganes", "Lemery", "Leon", "Maasin", "Miagao", "Mina", "New Lucena",
        "Oton", "Passi", "Pavia", "Pototan", "San Dionisio", "San Enrique",
        "San Joaquin", "San Miguel", "San Rafael", "Santa Barbara", "Sara",
        "Tigbauan", "Tubungan", "Zarraga"
    ],
    "Pangasinan": [
        "Agno", "Aguilar", "Alaminos", "Alcala", "Anda", "Asingan", "Balungao",
        "Bani", "Basista", "Bautista", "Bayambang", "Binalonan", "Binmaley",
        "Bolinao", "Bugallon", "Burgos", "Calasiao", "Dagupan", "Dasol",
        "Infanta", "Labrador", "Laoac", "Lingayen", "Mabini", "Malasiqui",
        "Manaoag", "Mangaldan", "Mangatarem", "Mapandan", "Natividad",
        "Pozorrubio", "Rosales", "San Carlos", "San Fabian", "San Jacinto",
        "San Manuel", "San Nicolas", "San Quintin", "Santa Barbara", "Santa Maria",
        "Santo Tomas", "Sison", "Sual", "Tayug", "Umingan", "Urbiztondo", "Urdaneta", "Villasis"
    ]
}

def get_all_provinces():
    """Get list of all provinces"""
    return sorted(PHILIPPINES_LOCATIONS.keys())

def get_cities_by_province(province):
    """Get list of cities for a specific province"""
    return sorted(PHILIPPINES_LOCATIONS.get(province, []))

def get_all_cities():
    """Get list of all cities from all provinces"""
    all_cities = []
    for cities in PHILIPPINES_LOCATIONS.values():
        all_cities.extend(cities)
    return sorted(set(all_cities))

