/* Canonical iterative world detail engine. No network or state writes. */
(function(root){
const catalog={
  "bread": [
    "baker",
    [
      "flour",
      "water",
      "fuel"
    ],
    "Bread and other baked staples"
  ],
  "flour": [
    "miller",
    [
      "grain",
      "mill",
      "transport"
    ],
    "Ground grain"
  ],
  "grain": [
    "farmer",
    [
      "seed",
      "water",
      "farm-tools",
      "land"
    ],
    "Cereal crops"
  ],
  "seed": [
    "farmer or seed merchant",
    [],
    "Saved or traded seed"
  ],
  "water": [
    "water carrier or household",
    [
      "water-source",
      "container"
    ],
    "Usable water"
  ],
  "water-source": [
    "watershed or waterworks",
    [],
    "Accessible water source"
  ],
  "fuel": [
    "fuel supplier",
    [
      "wood"
    ],
    "Cooking and heating fuel; substitute other fuel by context"
  ],
  "wood": [
    "woodcutter",
    [
      "trees",
      "axe",
      "transport"
    ],
    "Harvested timber or firewood"
  ],
  "trees": [
    "woodland or managed forestry",
    [],
    "Standing timber"
  ],
  "axe": [
    "smith and haft maker",
    [
      "iron",
      "wood",
      "forge",
      "sharpening"
    ],
    "Woodcutting axe"
  ],
  "sharpening": [
    "tool maintainer",
    [
      "abrasive"
    ],
    "Edge maintenance"
  ],
  "abrasive": [
    "quarry worker or merchant",
    [],
    "Whetstone or abrasive"
  ],
  "iron": [
    "smelter",
    [
      "ore",
      "fuel",
      "furnace"
    ],
    "Worked iron stock; scrap/import can substitute"
  ],
  "ore": [
    "miner",
    [
      "mining-tools",
      "mineral-deposit",
      "transport"
    ],
    "Iron-bearing ore"
  ],
  "mineral-deposit": [
    "geological source",
    [],
    "Mineable deposit"
  ],
  "mining-tools": [
    "toolmaker",
    [
      "iron",
      "wood",
      "sharpening"
    ],
    "Mining implements"
  ],
  "furnace": [
    "furnace builder",
    [
      "stone",
      "clay",
      "fuel"
    ],
    "Smelting furnace"
  ],
  "forge": [
    "smith",
    [
      "fuel",
      "anvil",
      "bellows"
    ],
    "Smithing facility"
  ],
  "anvil": [
    "metalworker",
    [
      "iron"
    ],
    "Anvil"
  ],
  "bellows": [
    "bellows maker",
    [
      "leather",
      "wood"
    ],
    "Air supply for traditional forge"
  ],
  "nails": [
    "smith",
    [
      "iron",
      "forge"
    ],
    "Metal fasteners; pegs/lashing may substitute"
  ],
  "pegs": [
    "woodworker",
    [
      "wood",
      "sharpening"
    ],
    "Wooden fasteners"
  ],
  "stone": [
    "quarry worker",
    [
      "mining-tools",
      "transport"
    ],
    "Building stone"
  ],
  "clay": [
    "clay digger",
    [
      "transport"
    ],
    "Clay"
  ],
  "mortar": [
    "mason or mortar maker",
    [
      "sand",
      "lime",
      "water"
    ],
    "Mortar"
  ],
  "sand": [
    "sand collector",
    [],
    "Sand"
  ],
  "lime": [
    "lime burner",
    [
      "limestone",
      "fuel"
    ],
    "Lime binder"
  ],
  "limestone": [
    "quarry worker",
    [],
    "Limestone"
  ],
  "housing": [
    "builder or household",
    [
      "timber",
      "fasteners",
      "roofing"
    ],
    "Shelter; alternate construction permitted"
  ],
  "timber": [
    "sawyer or carpenter",
    [
      "wood",
      "saw"
    ],
    "Prepared construction timber"
  ],
  "saw": [
    "toolmaker",
    [
      "iron",
      "wood",
      "sharpening"
    ],
    "Saw"
  ],
  "fasteners": [
    "builder or supplier",
    [
      "nails"
    ],
    "Fasteners; alternative recipe may use pegs"
  ],
  "roofing": [
    "roofer",
    [
      "timber",
      "thatch"
    ],
    "Default thatched roof"
  ],
  "thatch": [
    "thatcher or farmer",
    [
      "grain"
    ],
    "Straw or other roofing vegetation"
  ],
  "container": [
    "potter or cooper",
    [
      "clay",
      "fuel"
    ],
    "Default fired vessel; other materials possible"
  ],
  "mill": [
    "millwright",
    [
      "timber",
      "stone",
      "fasteners"
    ],
    "Mill or equivalent grinding facility"
  ],
  "farm-tools": [
    "toolmaker",
    [
      "wood",
      "iron",
      "sharpening"
    ],
    "Farm implements"
  ],
  "land": [
    "landholder or customary steward",
    [],
    "Access to suitable land"
  ],
  "transport": [
    "carrier",
    [
      "route"
    ],
    "Movement of supplies"
  ],
  "route": [
    "road, river or sea access",
    [],
    "Usable transport route"
  ],
  "leather": [
    "tanner",
    [
      "hide",
      "water",
      "tannins"
    ],
    "Processed hide"
  ],
  "hide": [
    "herder, hunter or butcher",
    [
      "livestock"
    ],
    "Animal hide"
  ],
  "tannins": [
    "bark collector or supplier",
    [
      "trees"
    ],
    "Default vegetable tanning agents"
  ],
  "livestock": [
    "herder",
    [
      "fodder",
      "water",
      "land"
    ],
    "Domesticated animals"
  ],
  "fodder": [
    "farmer or herder",
    [
      "land",
      "water"
    ],
    "Animal feed"
  ],
  "wool": [
    "shepherd or wool merchant",
    [
      "sheep",
      "shears"
    ],
    "Raw fleece"
  ],
  "sheep": [
    "shepherd",
    [
      "fodder",
      "water",
      "land"
    ],
    "Sheep"
  ],
  "shears": [
    "smith",
    [
      "iron",
      "sharpening"
    ],
    "Shearing tools"
  ],
  "yarn": [
    "spinner",
    [
      "wool"
    ],
    "Default wool yarn; alternate fiber recipes supported"
  ],
  "flax": [
    "flax grower",
    [
      "seed",
      "land",
      "water"
    ],
    "Flax fiber crop"
  ],
  "linen-yarn": [
    "flax processor and spinner",
    [
      "flax",
      "water"
    ],
    "Prepared linen yarn"
  ],
  "cloth": [
    "weaver",
    [
      "yarn",
      "loom"
    ],
    "Default wool cloth"
  ],
  "linen": [
    "weaver",
    [
      "linen-yarn",
      "loom"
    ],
    "Linen cloth"
  ],
  "loom": [
    "loom builder",
    [
      "wood",
      "fasteners"
    ],
    "Weaving equipment"
  ],
  "clothing": [
    "tailor or household sewer",
    [
      "cloth",
      "thread",
      "needle"
    ],
    "Clothing; replace cloth by context"
  ],
  "thread": [
    "spinner",
    [
      "yarn"
    ],
    "Sewing thread"
  ],
  "needle": [
    "needle maker",
    [
      "iron"
    ],
    "Default metal needle; bone/wood substitutes possible"
  ],
  "boots": [
    "cobbler",
    [
      "leather",
      "thread",
      "needle"
    ],
    "Leather footwear"
  ],
  "arrow": [
    "fletcher",
    [
      "shaft",
      "fletching",
      "arrowhead",
      "binding"
    ],
    "Traditional arrow"
  ],
  "shaft": [
    "shaft maker",
    [
      "wood",
      "sharpening"
    ],
    "Arrow shaft"
  ],
  "fletching": [
    "feather supplier",
    [
      "feathers"
    ],
    "Arrow stabilization"
  ],
  "feathers": [
    "poultry keeper or bird hunter",
    [
      "poultry"
    ],
    "Default domestic feathers; wild birds may substitute"
  ],
  "poultry": [
    "poultry keeper",
    [
      "fodder",
      "water"
    ],
    "Domestic birds"
  ],
  "arrowhead": [
    "smith",
    [
      "iron",
      "forge"
    ],
    "Default metal point; stone/bone alternatives"
  ],
  "binding": [
    "cord maker",
    [
      "thread"
    ],
    "Binding or adhesive substitute"
  ],
  "meat": [
    "butcher or hunter",
    [
      "livestock"
    ],
    "Default domestic meat"
  ],
  "fish": [
    "fisher",
    [
      "water-source",
      "fishing-tools"
    ],
    "Fish catch"
  ],
  "fishing-tools": [
    "net maker or toolmaker",
    [
      "thread",
      "wood"
    ],
    "Fishing implements"
  ],
  "wages": [
    "employer, customer or authority",
    [],
    "Payment or reciprocal compensation"
  ],
  "health": [
    "healer or household",
    [
      "water",
      "food",
      "rest"
    ],
    "Basic health maintenance"
  ],
  "food": [
    "household or food supplier",
    [
      "bread"
    ],
    "Default grain-based staple; change recipe by culture"
  ],
  "rest": [
    "household",
    [
      "housing"
    ],
    "Rest and recovery"
  ],
  "waste": [
    "household or waste worker",
    [
      "sanitation"
    ],
    "Disposal and sanitation"
  ],
  "sanitation": [
    "household or civic authority",
    [
      "water-source",
      "land"
    ],
    "Waste handling"
  ],
  "security": [
    "household, watch or authority",
    [
      "wages",
      "equipment"
    ],
    "Protection and response"
  ],
  "equipment": [
    "equipment supplier",
    [
      "clothing",
      "boots"
    ],
    "Basic working equipment"
  ],
  "orchard": [
    "fruit grower",
    [
      "land",
      "water",
      "seed",
      "farm-tools"
    ],
    "orchard"
  ],
  "fruit": [
    "orchard keeper",
    [
      "orchard",
      "transport"
    ],
    "fruit"
  ],
  "vegetables": [
    "market gardener",
    [
      "land",
      "seed",
      "water",
      "farm-tools"
    ],
    "vegetables"
  ],
  "root-crops": [
    "farmer",
    [
      "land",
      "seed",
      "water",
      "farm-tools"
    ],
    "root crops"
  ],
  "legumes": [
    "farmer",
    [
      "seed",
      "land",
      "water"
    ],
    "legumes"
  ],
  "herbs": [
    "herb grower",
    [
      "seed",
      "land",
      "water"
    ],
    "herbs"
  ],
  "spices": [
    "spice grower or trader",
    [
      "land",
      "seed",
      "transport"
    ],
    "spices"
  ],
  "vineyard": [
    "vintner or grower",
    [
      "land",
      "water",
      "farm-tools"
    ],
    "vineyard"
  ],
  "grapes": [
    "vine grower",
    [
      "vineyard",
      "transport"
    ],
    "grapes"
  ],
  "olives": [
    "orchard keeper",
    [
      "orchard",
      "transport"
    ],
    "olives"
  ],
  "oilseed": [
    "farmer",
    [
      "land",
      "seed",
      "water"
    ],
    "oilseed"
  ],
  "plant-oil": [
    "oil presser",
    [
      "oilseed",
      "press",
      "container"
    ],
    "plant oil"
  ],
  "press": [
    "millwright",
    [
      "timber",
      "stone",
      "fasteners"
    ],
    "press"
  ],
  "rice": [
    "rice grower",
    [
      "land",
      "water",
      "seed",
      "farm-tools"
    ],
    "rice"
  ],
  "maize": [
    "farmer",
    [
      "land",
      "water",
      "seed"
    ],
    "maize"
  ],
  "barley": [
    "farmer",
    [
      "land",
      "seed",
      "water"
    ],
    "barley"
  ],
  "hay": [
    "hay maker",
    [
      "fodder",
      "sickle",
      "storage"
    ],
    "hay"
  ],
  "sickle": [
    "smith",
    [
      "iron",
      "wood",
      "sharpening"
    ],
    "sickle"
  ],
  "plough": [
    "plough maker",
    [
      "timber",
      "iron",
      "draft-animal"
    ],
    "plough"
  ],
  "draft-animal": [
    "stock breeder",
    [
      "livestock",
      "hay",
      "water",
      "harness"
    ],
    "draft animal"
  ],
  "harness": [
    "harness maker",
    [
      "leather",
      "thread",
      "buckles"
    ],
    "harness"
  ],
  "buckles": [
    "metalworker",
    [
      "iron",
      "forge"
    ],
    "buckles"
  ],
  "irrigation": [
    "waterworks laborer",
    [
      "water-source",
      "ditch",
      "land"
    ],
    "irrigation"
  ],
  "ditch": [
    "ditch digger",
    [
      "land",
      "shovel"
    ],
    "ditch"
  ],
  "shovel": [
    "toolmaker",
    [
      "iron",
      "wood",
      "sharpening"
    ],
    "shovel"
  ],
  "manure": [
    "stock keeper",
    [
      "livestock"
    ],
    "manure"
  ],
  "compost": [
    "gardener",
    [
      "manure",
      "organic-waste"
    ],
    "compost"
  ],
  "organic-waste": [
    "household or food producer",
    [],
    "organic waste"
  ],
  "seed-store": [
    "seed steward",
    [
      "seed",
      "storage"
    ],
    "seed store"
  ],
  "granary": [
    "granary keeper",
    [
      "housing",
      "grain",
      "pest-control"
    ],
    "granary"
  ],
  "pest-control": [
    "household or pest catcher",
    [
      "traps",
      "storage"
    ],
    "pest control"
  ],
  "traps": [
    "trap maker",
    [
      "wood",
      "cordage"
    ],
    "traps"
  ],
  "storage": [
    "warehouse keeper or household",
    [
      "housing",
      "containers"
    ],
    "storage"
  ],
  "containers": [
    "potter or cooper",
    [
      "container",
      "barrel"
    ],
    "containers"
  ],
  "barrel": [
    "cooper",
    [
      "timber",
      "hoops",
      "sharpening"
    ],
    "barrel"
  ],
  "hoops": [
    "cooper or smith",
    [
      "iron",
      "forge"
    ],
    "hoops"
  ],
  "bees": [
    "beekeeper",
    [
      "habitat",
      "water"
    ],
    "bees"
  ],
  "habitat": [
    "land steward",
    [
      "land"
    ],
    "habitat"
  ],
  "honey": [
    "beekeeper",
    [
      "bees",
      "hive",
      "container"
    ],
    "honey"
  ],
  "wax": [
    "beekeeper",
    [
      "bees",
      "hive"
    ],
    "wax"
  ],
  "hive": [
    "hive maker",
    [
      "wood",
      "straw"
    ],
    "hive"
  ],
  "straw": [
    "farmer",
    [
      "grain"
    ],
    "straw"
  ],
  "mushrooms": [
    "forager or grower",
    [
      "habitat",
      "storage"
    ],
    "mushrooms"
  ],
  "forage": [
    "forager",
    [
      "habitat",
      "seasonal-access"
    ],
    "forage"
  ],
  "seasonal-access": [
    "land steward",
    [
      "route"
    ],
    "seasonal access"
  ],
  "water-wheel": [
    "millwright",
    [
      "timber",
      "fasteners",
      "water-source"
    ],
    "water wheel"
  ],
  "windmill": [
    "millwright",
    [
      "timber",
      "cloth",
      "stone"
    ],
    "windmill"
  ],
  "handmill": [
    "stoneworker",
    [
      "stone",
      "sharpening"
    ],
    "handmill"
  ],
  "grain-mill": [
    "miller",
    [
      "grain",
      "mill"
    ],
    "grain mill"
  ],
  "cattle": [
    "cattle keeper",
    [
      "fodder",
      "water",
      "land"
    ],
    "cattle"
  ],
  "goats": [
    "goat keeper",
    [
      "fodder",
      "water",
      "land"
    ],
    "goats"
  ],
  "pigs": [
    "swineherd",
    [
      "fodder",
      "water",
      "land"
    ],
    "pigs"
  ],
  "horse": [
    "horse breeder",
    [
      "fodder",
      "water",
      "stable"
    ],
    "horse"
  ],
  "stable": [
    "stable keeper",
    [
      "housing",
      "hay",
      "water"
    ],
    "stable"
  ],
  "pack-animal": [
    "stock breeder",
    [
      "livestock",
      "hay",
      "water",
      "harness"
    ],
    "pack animal"
  ],
  "eggs": [
    "poultry keeper",
    [
      "poultry",
      "fodder"
    ],
    "eggs"
  ],
  "milk": [
    "dairy keeper",
    [
      "cattle",
      "water",
      "container"
    ],
    "milk"
  ],
  "animal-fat": [
    "butcher",
    [
      "livestock",
      "container"
    ],
    "animal fat"
  ],
  "bone": [
    "butcher or bone collector",
    [
      "livestock"
    ],
    "bone"
  ],
  "horn": [
    "horn worker or butcher",
    [
      "livestock"
    ],
    "horn"
  ],
  "fur": [
    "trapper or herder",
    [
      "hide",
      "storage"
    ],
    "fur"
  ],
  "game": [
    "hunter",
    [
      "habitat",
      "hunting-gear"
    ],
    "game"
  ],
  "hunting-gear": [
    "hunter or gear maker",
    [
      "bow",
      "arrow",
      "boots"
    ],
    "hunting gear"
  ],
  "salt": [
    "salt producer or trader",
    [
      "salt-source",
      "fuel",
      "transport"
    ],
    "salt"
  ],
  "salt-source": [
    "salt miner or saltpan keeper",
    [
      "land"
    ],
    "salt source"
  ],
  "fishery": [
    "fishing community",
    [
      "fish",
      "boats",
      "storage"
    ],
    "fishery"
  ],
  "shellfish": [
    "shellfish gatherer",
    [
      "water-source",
      "seasonal-access"
    ],
    "shellfish"
  ],
  "seaweed": [
    "coastal gatherer",
    [
      "water-source",
      "seasonal-access"
    ],
    "seaweed"
  ],
  "cheese": [
    "cheesemaker",
    [
      "milk",
      "salt",
      "container"
    ],
    "cheese"
  ],
  "butter": [
    "dairy worker",
    [
      "milk",
      "container"
    ],
    "butter"
  ],
  "curds": [
    "dairy worker",
    [
      "milk",
      "container"
    ],
    "curds"
  ],
  "dried-meat": [
    "food preserver",
    [
      "meat",
      "salt",
      "storage"
    ],
    "dried meat"
  ],
  "smoked-fish": [
    "fish processor",
    [
      "fish",
      "fuel",
      "salt",
      "storage"
    ],
    "smoked fish"
  ],
  "pickles": [
    "food preserver",
    [
      "vegetables",
      "vinegar",
      "salt",
      "container"
    ],
    "pickles"
  ],
  "vinegar": [
    "fermenter",
    [
      "wine",
      "container"
    ],
    "vinegar"
  ],
  "beer": [
    "brewer",
    [
      "barley",
      "water",
      "fuel",
      "barrel"
    ],
    "beer"
  ],
  "ale": [
    "brewer",
    [
      "barley",
      "water",
      "fuel",
      "barrel"
    ],
    "ale"
  ],
  "wine": [
    "vintner",
    [
      "grapes",
      "barrel",
      "storage"
    ],
    "wine"
  ],
  "cider": [
    "cider maker",
    [
      "fruit",
      "press",
      "barrel"
    ],
    "cider"
  ],
  "spirits": [
    "distiller",
    [
      "fermented-drink",
      "still",
      "fuel"
    ],
    "spirits"
  ],
  "fermented-drink": [
    "brewer",
    [
      "grain",
      "water",
      "container"
    ],
    "fermented drink"
  ],
  "still": [
    "coppersmith",
    [
      "copper",
      "tin",
      "container"
    ],
    "still"
  ],
  "tea": [
    "tea grower or importer",
    [
      "herbs",
      "transport",
      "storage"
    ],
    "tea"
  ],
  "porridge": [
    "cook",
    [
      "grain",
      "water",
      "fuel",
      "pot"
    ],
    "porridge"
  ],
  "stew": [
    "cook",
    [
      "vegetables",
      "food",
      "water",
      "pot",
      "fuel"
    ],
    "stew"
  ],
  "pot": [
    "potter or smith",
    [
      "clay",
      "fuel"
    ],
    "pot"
  ],
  "rations": [
    "food provisioner",
    [
      "dried-meat",
      "bread",
      "salt",
      "storage"
    ],
    "rations"
  ],
  "travel-biscuit": [
    "baker",
    [
      "flour",
      "water",
      "fuel",
      "storage"
    ],
    "travel biscuit"
  ],
  "meal-service": [
    "cook or innkeeper",
    [
      "food",
      "water",
      "fuel",
      "kitchen"
    ],
    "meal service"
  ],
  "kitchen": [
    "cook or builder",
    [
      "housing",
      "pot",
      "hearth",
      "water"
    ],
    "kitchen"
  ],
  "hearth": [
    "mason",
    [
      "stone",
      "mortar",
      "fuel"
    ],
    "hearth"
  ],
  "oven": [
    "oven builder",
    [
      "clay",
      "stone",
      "fuel"
    ],
    "oven"
  ],
  "pastry": [
    "baker",
    [
      "flour",
      "butter",
      "eggs",
      "oven"
    ],
    "pastry"
  ],
  "sweets": [
    "confectioner",
    [
      "honey",
      "fruit",
      "fuel"
    ],
    "sweets"
  ],
  "market-food": [
    "food vendor",
    [
      "food",
      "market",
      "transport"
    ],
    "market food"
  ],
  "fish-market": [
    "fishmonger",
    [
      "fish",
      "storage",
      "market"
    ],
    "fish market"
  ],
  "meat-market": [
    "butcher",
    [
      "meat",
      "storage",
      "market"
    ],
    "meat market"
  ],
  "ice": [
    "ice cutter or importer",
    [
      "cold-source",
      "storage"
    ],
    "ice"
  ],
  "cold-source": [
    "natural cold or engineered cooling",
    [],
    "cold source"
  ],
  "cold-store": [
    "storekeeper",
    [
      "housing",
      "ice",
      "storage"
    ],
    "cold store"
  ],
  "cooking-utensils": [
    "utensil maker",
    [
      "wood",
      "iron",
      "clay"
    ],
    "cooking utensils"
  ],
  "tableware": [
    "potter or woodworker",
    [
      "clay",
      "wood",
      "fuel"
    ],
    "tableware"
  ],
  "animal-slaughter": [
    "butcher",
    [
      "livestock",
      "knives",
      "water",
      "waste"
    ],
    "animal slaughter"
  ],
  "knives": [
    "cutler",
    [
      "iron",
      "wood",
      "sharpening"
    ],
    "knives"
  ],
  "food-preservation": [
    "household or preserver",
    [
      "salt",
      "storage",
      "container"
    ],
    "food preservation"
  ],
  "cotton": [
    "cotton grower",
    [
      "land",
      "seed",
      "water"
    ],
    "cotton"
  ],
  "hemp": [
    "hemp grower",
    [
      "land",
      "seed",
      "water"
    ],
    "hemp"
  ],
  "silk": [
    "silk producer or trader",
    [
      "silkworms",
      "transport"
    ],
    "silk"
  ],
  "silkworms": [
    "silk keeper",
    [
      "mulberry",
      "habitat"
    ],
    "silkworms"
  ],
  "mulberry": [
    "orchard keeper",
    [
      "orchard"
    ],
    "mulberry"
  ],
  "cotton-yarn": [
    "spinner",
    [
      "cotton",
      "spindle"
    ],
    "cotton yarn"
  ],
  "hemp-fiber": [
    "fiber processor",
    [
      "hemp",
      "water"
    ],
    "hemp fiber"
  ],
  "silk-yarn": [
    "silk spinner",
    [
      "silk",
      "spindle"
    ],
    "silk yarn"
  ],
  "spindle": [
    "woodturner",
    [
      "wood",
      "sharpening"
    ],
    "spindle"
  ],
  "spinning-wheel": [
    "woodworker",
    [
      "timber",
      "spindle",
      "fasteners"
    ],
    "spinning wheel"
  ],
  "cordage": [
    "rope maker",
    [
      "hemp-fiber",
      "spindle"
    ],
    "cordage"
  ],
  "rope": [
    "rope maker",
    [
      "cordage"
    ],
    "rope"
  ],
  "canvas": [
    "weaver",
    [
      "hemp-fiber",
      "loom"
    ],
    "canvas"
  ],
  "felt": [
    "felt maker",
    [
      "wool",
      "water"
    ],
    "felt"
  ],
  "dye-plants": [
    "dye grower",
    [
      "land",
      "water",
      "seed"
    ],
    "dye plants"
  ],
  "dye": [
    "dyer",
    [
      "dye-plants",
      "water",
      "container"
    ],
    "dye"
  ],
  "mordant": [
    "dye supplier",
    [
      "mineral-deposit",
      "water"
    ],
    "mordant"
  ],
  "dyed-cloth": [
    "dyer",
    [
      "cloth",
      "dye",
      "mordant",
      "fuel"
    ],
    "dyed cloth"
  ],
  "bleached-cloth": [
    "cloth finisher",
    [
      "cloth",
      "water",
      "land"
    ],
    "bleached cloth"
  ],
  "cotton-cloth": [
    "weaver",
    [
      "cotton-yarn",
      "loom"
    ],
    "cotton cloth"
  ],
  "silk-cloth": [
    "weaver",
    [
      "silk-yarn",
      "loom"
    ],
    "silk cloth"
  ],
  "padded-cloth": [
    "tailor",
    [
      "cloth",
      "wool",
      "thread"
    ],
    "padded cloth"
  ],
  "cloak": [
    "tailor",
    [
      "cloth",
      "thread",
      "buckles"
    ],
    "cloak"
  ],
  "coat": [
    "tailor",
    [
      "cloth",
      "thread",
      "needle"
    ],
    "coat"
  ],
  "gloves": [
    "glovemaker",
    [
      "leather",
      "thread",
      "needle"
    ],
    "gloves"
  ],
  "hat": [
    "hatter",
    [
      "felt",
      "cloth",
      "thread"
    ],
    "hat"
  ],
  "belt": [
    "leatherworker",
    [
      "leather",
      "buckles"
    ],
    "belt"
  ],
  "bag": [
    "bag maker",
    [
      "cloth",
      "leather",
      "thread"
    ],
    "bag"
  ],
  "sack": [
    "sack maker",
    [
      "canvas",
      "thread"
    ],
    "sack"
  ],
  "blanket": [
    "weaver",
    [
      "wool",
      "loom"
    ],
    "blanket"
  ],
  "bedroll": [
    "tailor",
    [
      "blanket",
      "canvas",
      "thread"
    ],
    "bedroll"
  ],
  "tent": [
    "tentmaker",
    [
      "canvas",
      "rope",
      "pegs"
    ],
    "tent"
  ],
  "sailcloth": [
    "sailmaker",
    [
      "canvas",
      "thread"
    ],
    "sailcloth"
  ],
  "sail": [
    "sailmaker",
    [
      "sailcloth",
      "rope",
      "thread"
    ],
    "sail"
  ],
  "net": [
    "net maker",
    [
      "cordage",
      "needle"
    ],
    "net"
  ],
  "laundry": [
    "launderer or household",
    [
      "water",
      "soap",
      "fuel"
    ],
    "laundry"
  ],
  "soap": [
    "soap maker",
    [
      "animal-fat",
      "alkali",
      "water"
    ],
    "soap"
  ],
  "alkali": [
    "ash processor",
    [
      "wood-ash",
      "water"
    ],
    "alkali"
  ],
  "wood-ash": [
    "fuel user",
    [
      "fuel"
    ],
    "wood ash"
  ],
  "buttons": [
    "button maker",
    [
      "bone",
      "horn",
      "wood"
    ],
    "buttons"
  ],
  "laces": [
    "cord maker",
    [
      "cordage"
    ],
    "laces"
  ],
  "embroidery": [
    "embroiderer",
    [
      "cloth",
      "thread",
      "needle"
    ],
    "embroidery"
  ],
  "rug": [
    "weaver",
    [
      "wool",
      "loom"
    ],
    "rug"
  ],
  "basket": [
    "basketmaker",
    [
      "reeds",
      "cordage"
    ],
    "basket"
  ],
  "reeds": [
    "reed cutter",
    [
      "water-source",
      "seasonal-access"
    ],
    "reeds"
  ],
  "mat": [
    "mat maker",
    [
      "reeds",
      "cordage"
    ],
    "mat"
  ],
  "parchment": [
    "parchment maker",
    [
      "hide",
      "water",
      "sharpening"
    ],
    "parchment"
  ],
  "charcoal": [
    "charcoal burner",
    [
      "wood",
      "kiln"
    ],
    "charcoal"
  ],
  "kiln": [
    "kiln builder",
    [
      "clay",
      "stone",
      "fuel"
    ],
    "kiln"
  ],
  "coal": [
    "coal miner",
    [
      "mineral-deposit",
      "mining-tools",
      "transport"
    ],
    "coal"
  ],
  "copper-ore": [
    "miner",
    [
      "mineral-deposit",
      "mining-tools",
      "transport"
    ],
    "copper ore"
  ],
  "tin-ore": [
    "miner",
    [
      "mineral-deposit",
      "mining-tools",
      "transport"
    ],
    "tin ore"
  ],
  "lead-ore": [
    "miner",
    [
      "mineral-deposit",
      "mining-tools",
      "transport"
    ],
    "lead ore"
  ],
  "silver-ore": [
    "miner",
    [
      "mineral-deposit",
      "mining-tools",
      "transport"
    ],
    "silver ore"
  ],
  "gold-ore": [
    "miner",
    [
      "mineral-deposit",
      "mining-tools",
      "transport"
    ],
    "gold ore"
  ],
  "copper": [
    "smelter",
    [
      "copper-ore",
      "fuel",
      "furnace"
    ],
    "copper"
  ],
  "tin": [
    "smelter",
    [
      "tin-ore",
      "fuel",
      "furnace"
    ],
    "tin"
  ],
  "lead": [
    "smelter",
    [
      "lead-ore",
      "fuel",
      "furnace"
    ],
    "lead"
  ],
  "silver": [
    "refiner",
    [
      "silver-ore",
      "fuel",
      "furnace"
    ],
    "silver"
  ],
  "gold": [
    "refiner",
    [
      "gold-ore",
      "fuel",
      "furnace"
    ],
    "gold"
  ],
  "bronze": [
    "founder",
    [
      "copper",
      "tin",
      "furnace"
    ],
    "bronze"
  ],
  "zinc-ore": [
    "miner",
    [
      "mineral-deposit",
      "mining-tools",
      "transport"
    ],
    "zinc ore"
  ],
  "zinc": [
    "refiner",
    [
      "zinc-ore",
      "fuel",
      "furnace"
    ],
    "zinc"
  ],
  "brass": [
    "founder",
    [
      "copper",
      "zinc",
      "furnace"
    ],
    "brass"
  ],
  "steel": [
    "steelmaker",
    [
      "iron",
      "charcoal",
      "furnace"
    ],
    "steel"
  ],
  "scrap-metal": [
    "salvager",
    [
      "transport",
      "storage"
    ],
    "scrap metal"
  ],
  "cast-metal": [
    "founder",
    [
      "iron",
      "mould",
      "furnace"
    ],
    "cast metal"
  ],
  "mould": [
    "mould maker",
    [
      "clay",
      "sand"
    ],
    "mould"
  ],
  "metal-sheet": [
    "metalworker",
    [
      "iron",
      "forge",
      "hammer"
    ],
    "metal sheet"
  ],
  "wire": [
    "wire drawer",
    [
      "iron",
      "drawplate",
      "forge"
    ],
    "wire"
  ],
  "drawplate": [
    "toolmaker",
    [
      "steel",
      "forge"
    ],
    "drawplate"
  ],
  "hammer": [
    "smith",
    [
      "iron",
      "wood",
      "forge"
    ],
    "hammer"
  ],
  "tongs": [
    "smith",
    [
      "iron",
      "forge"
    ],
    "tongs"
  ],
  "file": [
    "toolmaker",
    [
      "steel",
      "forge"
    ],
    "file"
  ],
  "chisel": [
    "toolmaker",
    [
      "steel",
      "forge",
      "sharpening"
    ],
    "chisel"
  ],
  "drill": [
    "toolmaker",
    [
      "iron",
      "wood",
      "sharpening"
    ],
    "drill"
  ],
  "rivet": [
    "smith",
    [
      "iron",
      "forge"
    ],
    "rivet"
  ],
  "hinges": [
    "smith",
    [
      "iron",
      "forge"
    ],
    "hinges"
  ],
  "chain": [
    "chain maker",
    [
      "iron",
      "forge"
    ],
    "chain"
  ],
  "lock": [
    "locksmith",
    [
      "iron",
      "brass",
      "file"
    ],
    "lock"
  ],
  "key": [
    "locksmith",
    [
      "iron",
      "file"
    ],
    "key"
  ],
  "spring": [
    "metalworker",
    [
      "steel",
      "forge"
    ],
    "spring"
  ],
  "metal-pipe": [
    "metalworker",
    [
      "copper",
      "metal-sheet"
    ],
    "metal pipe"
  ],
  "coin": [
    "mint worker",
    [
      "silver",
      "die",
      "authority"
    ],
    "coin"
  ],
  "die": [
    "engraver",
    [
      "steel",
      "chisel"
    ],
    "die"
  ],
  "gemstone": [
    "miner or trader",
    [
      "mineral-deposit",
      "mining-tools"
    ],
    "gemstone"
  ],
  "cut-gem": [
    "lapidary",
    [
      "gemstone",
      "abrasive",
      "water"
    ],
    "cut gem"
  ],
  "jewelry": [
    "jeweler",
    [
      "gold",
      "cut-gem",
      "wire"
    ],
    "jewelry"
  ],
  "rare-metal": [
    "specialist supplier",
    [
      "mineral-deposit",
      "transport"
    ],
    "rare metal"
  ],
  "light-metal": [
    "specialist metalworker",
    [
      "rare-metal",
      "forge"
    ],
    "light metal"
  ],
  "hardened-alloy": [
    "specialist metalworker",
    [
      "rare-metal",
      "steel",
      "furnace"
    ],
    "hardened alloy"
  ],
  "alchemical-silver": [
    "alchemist or metalworker",
    [
      "silver",
      "alchemy-workshop",
      "iron"
    ],
    "alchemical silver"
  ],
  "precious-metal": [
    "goldsmith or trader",
    [
      "gold",
      "silver"
    ],
    "precious metal"
  ],
  "brick": [
    "brickmaker",
    [
      "clay",
      "kiln",
      "fuel"
    ],
    "brick"
  ],
  "tile": [
    "tile maker",
    [
      "clay",
      "kiln",
      "fuel"
    ],
    "tile"
  ],
  "cut-stone": [
    "stonemason",
    [
      "stone",
      "chisel",
      "transport"
    ],
    "cut stone"
  ],
  "gravel": [
    "quarry worker",
    [
      "stone",
      "transport"
    ],
    "gravel"
  ],
  "plaster": [
    "plasterer",
    [
      "lime",
      "sand",
      "water"
    ],
    "plaster"
  ],
  "glass-sand": [
    "sand collector",
    [
      "sand"
    ],
    "glass sand"
  ],
  "glass": [
    "glassmaker",
    [
      "glass-sand",
      "alkali",
      "kiln"
    ],
    "glass"
  ],
  "window": [
    "glazier",
    [
      "glass",
      "timber",
      "fasteners"
    ],
    "window"
  ],
  "door": [
    "carpenter",
    [
      "timber",
      "hinges",
      "fasteners"
    ],
    "door"
  ],
  "floor": [
    "builder",
    [
      "timber",
      "fasteners"
    ],
    "floor"
  ],
  "foundation": [
    "mason",
    [
      "cut-stone",
      "mortar",
      "gravel"
    ],
    "foundation"
  ],
  "wall": [
    "builder",
    [
      "brick",
      "mortar"
    ],
    "wall"
  ],
  "roof-tile": [
    "tiler",
    [
      "tile",
      "timber"
    ],
    "roof tile"
  ],
  "wood-shingle": [
    "shingle maker",
    [
      "wood",
      "sharpening"
    ],
    "wood shingle"
  ],
  "insulation": [
    "builder",
    [
      "straw",
      "cloth"
    ],
    "insulation"
  ],
  "mud-brick": [
    "brickmaker",
    [
      "clay",
      "straw",
      "water"
    ],
    "mud brick"
  ],
  "wattle": [
    "builder",
    [
      "reeds",
      "wood"
    ],
    "wattle"
  ],
  "daub": [
    "builder",
    [
      "clay",
      "straw",
      "water"
    ],
    "daub"
  ],
  "wattle-wall": [
    "builder",
    [
      "wattle",
      "daub",
      "timber"
    ],
    "wattle wall"
  ],
  "stone-house": [
    "builder",
    [
      "foundation",
      "cut-stone",
      "mortar",
      "roofing"
    ],
    "stone house"
  ],
  "timber-house": [
    "builder",
    [
      "foundation",
      "timber",
      "fasteners",
      "roofing"
    ],
    "timber house"
  ],
  "bridge": [
    "bridge builder",
    [
      "timber",
      "cut-stone",
      "rope",
      "foundation"
    ],
    "bridge"
  ],
  "road": [
    "road crew",
    [
      "gravel",
      "stone",
      "land",
      "shovel"
    ],
    "road"
  ],
  "well": [
    "well digger",
    [
      "water-source",
      "stone",
      "rope",
      "bucket"
    ],
    "well"
  ],
  "bucket": [
    "cooper",
    [
      "timber",
      "hoops"
    ],
    "bucket"
  ],
  "cistern": [
    "mason",
    [
      "stone",
      "mortar",
      "water"
    ],
    "cistern"
  ],
  "aqueduct": [
    "waterworks builder",
    [
      "cut-stone",
      "mortar",
      "route"
    ],
    "aqueduct"
  ],
  "drain": [
    "drain builder",
    [
      "stone",
      "brick",
      "land"
    ],
    "drain"
  ],
  "sewer": [
    "waterworks crew",
    [
      "drain",
      "sanitation",
      "land"
    ],
    "sewer"
  ],
  "latrine": [
    "builder or household",
    [
      "housing",
      "land",
      "sanitation"
    ],
    "latrine"
  ],
  "public-bath": [
    "bath keeper",
    [
      "housing",
      "water",
      "fuel",
      "drain"
    ],
    "public bath"
  ],
  "fence": [
    "builder",
    [
      "wood",
      "fasteners"
    ],
    "fence"
  ],
  "gate": [
    "carpenter or smith",
    [
      "timber",
      "hinges",
      "lock"
    ],
    "gate"
  ],
  "watchtower": [
    "builder",
    [
      "foundation",
      "timber",
      "roofing"
    ],
    "watchtower"
  ],
  "fortification": [
    "military engineer",
    [
      "wall",
      "gate",
      "watchtower"
    ],
    "fortification"
  ],
  "dock": [
    "dock builder",
    [
      "timber",
      "fasteners",
      "water-source"
    ],
    "dock"
  ],
  "wharf": [
    "dock builder",
    [
      "cut-stone",
      "timber",
      "fasteners"
    ],
    "wharf"
  ],
  "warehouse": [
    "builder or storekeeper",
    [
      "housing",
      "storage",
      "lock"
    ],
    "warehouse"
  ],
  "workshop": [
    "artisan or builder",
    [
      "housing",
      "workbench",
      "lighting"
    ],
    "workshop"
  ],
  "workbench": [
    "carpenter",
    [
      "timber",
      "fasteners"
    ],
    "workbench"
  ],
  "market": [
    "market steward",
    [
      "route",
      "stalls",
      "authority"
    ],
    "market"
  ],
  "stalls": [
    "carpenter",
    [
      "timber",
      "canvas",
      "fasteners"
    ],
    "stalls"
  ],
  "inn": [
    "innkeeper",
    [
      "housing",
      "meal-service",
      "bed",
      "stable"
    ],
    "inn"
  ],
  "bed": [
    "carpenter or household",
    [
      "timber",
      "blanket"
    ],
    "bed"
  ],
  "chair": [
    "joiner",
    [
      "timber",
      "pegs"
    ],
    "chair"
  ],
  "table": [
    "joiner",
    [
      "timber",
      "pegs"
    ],
    "table"
  ],
  "chest": [
    "joiner",
    [
      "timber",
      "hinges",
      "lock"
    ],
    "chest"
  ],
  "shelf": [
    "carpenter",
    [
      "timber",
      "pegs"
    ],
    "shelf"
  ],
  "lighting": [
    "household or chandler",
    [
      "candle"
    ],
    "lighting"
  ],
  "candle": [
    "chandler",
    [
      "wax",
      "wicks"
    ],
    "candle"
  ],
  "wicks": [
    "spinner",
    [
      "thread"
    ],
    "wicks"
  ],
  "lamp": [
    "lamp maker",
    [
      "container",
      "plant-oil",
      "wicks"
    ],
    "lamp"
  ],
  "lantern": [
    "lantern maker",
    [
      "glass",
      "metal-sheet",
      "lamp"
    ],
    "lantern"
  ],
  "torch": [
    "torch maker",
    [
      "wood",
      "cloth",
      "plant-oil"
    ],
    "torch"
  ],
  "firewood": [
    "woodcutter",
    [
      "wood",
      "transport"
    ],
    "firewood"
  ],
  "firebreak": [
    "civic labor crew",
    [
      "land",
      "shovel"
    ],
    "firebreak"
  ],
  "fire-response": [
    "fire watch",
    [
      "water",
      "bucket",
      "authority"
    ],
    "fire response"
  ],
  "cart": [
    "cartwright",
    [
      "timber",
      "wheel",
      "axle",
      "fasteners"
    ],
    "cart"
  ],
  "wagon": [
    "wagonwright",
    [
      "timber",
      "wheel",
      "axle",
      "harness"
    ],
    "wagon"
  ],
  "wheel": [
    "wheelwright",
    [
      "wood",
      "hoops",
      "axle"
    ],
    "wheel"
  ],
  "axle": [
    "smith or wheelwright",
    [
      "iron",
      "wood",
      "sharpening"
    ],
    "axle"
  ],
  "saddle": [
    "saddler",
    [
      "leather",
      "timber",
      "thread"
    ],
    "saddle"
  ],
  "saddlebags": [
    "leatherworker",
    [
      "leather",
      "thread",
      "buckles"
    ],
    "saddlebags"
  ],
  "reins": [
    "harness maker",
    [
      "leather",
      "buckles"
    ],
    "reins"
  ],
  "horseshoe": [
    "farrier",
    [
      "iron",
      "forge",
      "nails"
    ],
    "horseshoe"
  ],
  "horse-care": [
    "stable keeper or farrier",
    [
      "horse",
      "hay",
      "water",
      "horseshoe"
    ],
    "horse care"
  ],
  "stirrup": [
    "smith or leatherworker",
    [
      "iron",
      "leather"
    ],
    "stirrup"
  ],
  "pack-saddle": [
    "saddler",
    [
      "saddle",
      "rope"
    ],
    "pack saddle"
  ],
  "caravan": [
    "caravan organizer",
    [
      "wagon",
      "pack-animal",
      "rations",
      "route",
      "security"
    ],
    "caravan"
  ],
  "carriage": [
    "coachbuilder",
    [
      "wagon",
      "clothing",
      "seat"
    ],
    "carriage"
  ],
  "seat": [
    "upholsterer",
    [
      "wood",
      "cloth",
      "wool"
    ],
    "seat"
  ],
  "toll": [
    "road authority",
    [
      "authority",
      "ledger"
    ],
    "toll"
  ],
  "waystation": [
    "route keeper",
    [
      "inn",
      "water",
      "route"
    ],
    "waystation"
  ],
  "guide-service": [
    "local guide",
    [
      "route",
      "maps",
      "rations"
    ],
    "guide service"
  ],
  "messenger-service": [
    "courier",
    [
      "route",
      "transport",
      "wages"
    ],
    "messenger service"
  ],
  "boat": [
    "boatwright",
    [
      "timber",
      "fasteners",
      "caulking"
    ],
    "boat"
  ],
  "boats": [
    "boatwright",
    [
      "boat"
    ],
    "boats"
  ],
  "caulking": [
    "shipwright",
    [
      "fiber-packing",
      "resin"
    ],
    "caulking"
  ],
  "fiber-packing": [
    "rope maker",
    [
      "hemp-fiber"
    ],
    "fiber packing"
  ],
  "resin": [
    "forest worker",
    [
      "trees"
    ],
    "resin"
  ],
  "oar": [
    "woodworker",
    [
      "wood",
      "sharpening"
    ],
    "oar"
  ],
  "raft": [
    "river worker",
    [
      "wood",
      "rope"
    ],
    "raft"
  ],
  "sailing-ship": [
    "shipwright",
    [
      "timber",
      "sail",
      "rigging",
      "anchor",
      "caulking"
    ],
    "sailing ship"
  ],
  "rigging": [
    "rigger",
    [
      "rope",
      "blocks"
    ],
    "rigging"
  ],
  "blocks": [
    "woodworker",
    [
      "wood",
      "iron",
      "rope"
    ],
    "blocks"
  ],
  "anchor": [
    "smith",
    [
      "iron",
      "forge",
      "chain"
    ],
    "anchor"
  ],
  "shipyard": [
    "shipbuilder",
    [
      "dock",
      "workshop",
      "timber",
      "transport"
    ],
    "shipyard"
  ],
  "harbor-service": [
    "harbor steward",
    [
      "dock",
      "authority",
      "storage"
    ],
    "harbor service"
  ],
  "navigation": [
    "navigator",
    [
      "maps",
      "compass",
      "route"
    ],
    "navigation"
  ],
  "compass": [
    "instrument maker",
    [
      "iron",
      "brass",
      "magnetic-stone"
    ],
    "compass"
  ],
  "magnetic-stone": [
    "mineral collector",
    [
      "mineral-deposit"
    ],
    "magnetic stone"
  ],
  "maps": [
    "cartographer",
    [
      "paper",
      "ink",
      "survey"
    ],
    "maps"
  ],
  "survey": [
    "surveyor",
    [
      "measuring-tools",
      "route"
    ],
    "survey"
  ],
  "measuring-tools": [
    "instrument maker",
    [
      "wood",
      "brass",
      "thread"
    ],
    "measuring tools"
  ],
  "ferry-service": [
    "ferryman",
    [
      "boat",
      "route",
      "oar"
    ],
    "ferry service"
  ],
  "freight-service": [
    "carrier",
    [
      "transport",
      "storage",
      "route"
    ],
    "freight service"
  ],
  "warehouse-service": [
    "storekeeper",
    [
      "warehouse",
      "ledger",
      "wages"
    ],
    "warehouse service"
  ],
  "lighthouse": [
    "light keeper",
    [
      "tower",
      "lighting",
      "water"
    ],
    "lighthouse"
  ],
  "tower": [
    "builder",
    [
      "foundation",
      "wall",
      "roofing"
    ],
    "tower"
  ],
  "bow": [
    "bowyer",
    [
      "wood",
      "bowstring",
      "sharpening"
    ],
    "bow"
  ],
  "bowstring": [
    "string maker",
    [
      "cordage",
      "wax"
    ],
    "bowstring"
  ],
  "crossbow": [
    "bowyer or mechanism maker",
    [
      "wood",
      "steel",
      "bowstring",
      "mechanism"
    ],
    "crossbow"
  ],
  "mechanism": [
    "mechanism maker",
    [
      "iron",
      "spring",
      "file"
    ],
    "mechanism"
  ],
  "bolt": [
    "fletcher",
    [
      "shaft",
      "arrowhead",
      "binding"
    ],
    "bolt"
  ],
  "quiver": [
    "leatherworker",
    [
      "leather",
      "thread"
    ],
    "quiver"
  ],
  "spear": [
    "smith and haft maker",
    [
      "iron",
      "wood",
      "sharpening"
    ],
    "spear"
  ],
  "staff": [
    "woodworker",
    [
      "wood",
      "sharpening"
    ],
    "staff"
  ],
  "club": [
    "woodworker",
    [
      "wood",
      "sharpening"
    ],
    "club"
  ],
  "sling": [
    "leatherworker",
    [
      "leather",
      "cordage"
    ],
    "sling"
  ],
  "sling-stone": [
    "stoneworker",
    [
      "stone"
    ],
    "sling stone"
  ],
  "sword": [
    "bladesmith",
    [
      "steel",
      "wood",
      "leather",
      "forge",
      "sharpening"
    ],
    "sword"
  ],
  "dagger": [
    "cutler",
    [
      "steel",
      "wood",
      "sharpening"
    ],
    "dagger"
  ],
  "scabbard": [
    "scabbard maker",
    [
      "wood",
      "leather",
      "thread"
    ],
    "scabbard"
  ],
  "shield": [
    "shield maker",
    [
      "timber",
      "leather",
      "iron"
    ],
    "shield"
  ],
  "leather-armor": [
    "armorer",
    [
      "leather",
      "thread",
      "buckles"
    ],
    "leather armor"
  ],
  "padded-armor": [
    "tailor",
    [
      "padded-cloth",
      "thread"
    ],
    "padded armor"
  ],
  "mail-armor": [
    "armorer",
    [
      "wire",
      "iron",
      "rivet",
      "forge"
    ],
    "mail armor"
  ],
  "plate-armor": [
    "armorer",
    [
      "steel",
      "metal-sheet",
      "leather",
      "rivet"
    ],
    "plate armor"
  ],
  "helmet": [
    "armorer",
    [
      "metal-sheet",
      "leather",
      "forge"
    ],
    "helmet"
  ],
  "masterwork-weapon": [
    "specialist smith",
    [
      "sword",
      "workshop",
      "precision-tools"
    ],
    "masterwork weapon"
  ],
  "masterwork-armor": [
    "specialist armorer",
    [
      "plate-armor",
      "workshop",
      "precision-tools"
    ],
    "masterwork armor"
  ],
  "precision-tools": [
    "toolmaker",
    [
      "steel",
      "file",
      "measuring-tools"
    ],
    "precision tools"
  ],
  "backpack": [
    "leatherworker",
    [
      "canvas",
      "leather",
      "thread",
      "buckles"
    ],
    "backpack"
  ],
  "waterskin": [
    "leatherworker",
    [
      "leather",
      "thread",
      "wax"
    ],
    "waterskin"
  ],
  "flask": [
    "glassmaker or potter",
    [
      "glass",
      "container"
    ],
    "flask"
  ],
  "vial": [
    "glassmaker",
    [
      "glass",
      "kiln"
    ],
    "vial"
  ],
  "climbing-gear": [
    "gear maker",
    [
      "rope",
      "iron",
      "leather"
    ],
    "climbing gear"
  ],
  "grappling-hook": [
    "smith",
    [
      "iron",
      "forge"
    ],
    "grappling hook"
  ],
  "ladder": [
    "carpenter",
    [
      "wood",
      "fasteners"
    ],
    "ladder"
  ],
  "crowbar": [
    "smith",
    [
      "steel",
      "forge"
    ],
    "crowbar"
  ],
  "pick": [
    "toolmaker",
    [
      "steel",
      "wood",
      "sharpening"
    ],
    "pick"
  ],
  "sledge": [
    "smith and haft maker",
    [
      "iron",
      "wood",
      "forge"
    ],
    "sledge"
  ],
  "piton": [
    "smith",
    [
      "iron",
      "forge"
    ],
    "piton"
  ],
  "manacles": [
    "locksmith",
    [
      "chain",
      "lock",
      "iron"
    ],
    "manacles"
  ],
  "lock-tools": [
    "toolmaker",
    [
      "steel",
      "file"
    ],
    "lock tools"
  ],
  "mirror": [
    "glassmaker or metalworker",
    [
      "glass",
      "silver"
    ],
    "mirror"
  ],
  "magnifier": [
    "lens maker",
    [
      "glass",
      "abrasive"
    ],
    "magnifier"
  ],
  "spyglass": [
    "instrument maker",
    [
      "glass",
      "brass",
      "magnifier"
    ],
    "spyglass"
  ],
  "hourglass": [
    "instrument maker",
    [
      "glass",
      "sand",
      "wood"
    ],
    "hourglass"
  ],
  "bell": [
    "bell founder",
    [
      "bronze",
      "mould",
      "furnace"
    ],
    "bell"
  ],
  "whistle": [
    "instrument maker",
    [
      "wood",
      "brass"
    ],
    "whistle"
  ],
  "signal-flag": [
    "tailor",
    [
      "cloth",
      "thread"
    ],
    "signal flag"
  ],
  "chalk": [
    "quarry worker",
    [
      "stone"
    ],
    "chalk"
  ],
  "tinder": [
    "household or supplier",
    [
      "dry-fiber"
    ],
    "tinder"
  ],
  "dry-fiber": [
    "fiber collector",
    [
      "wood",
      "hemp-fiber"
    ],
    "dry fiber"
  ],
  "fire-kit": [
    "toolmaker",
    [
      "tinder",
      "steel",
      "flint"
    ],
    "fire kit"
  ],
  "flint": [
    "mineral collector",
    [
      "stone"
    ],
    "flint"
  ],
  "whetstone": [
    "stoneworker",
    [
      "abrasive"
    ],
    "whetstone"
  ],
  "sewing-kit": [
    "needle maker or tailor",
    [
      "needle",
      "thread",
      "container"
    ],
    "sewing kit"
  ],
  "repair-kit": [
    "artisan",
    [
      "hammer",
      "needle",
      "thread",
      "fasteners"
    ],
    "repair kit"
  ],
  "artisan-tools": [
    "toolmaker",
    [
      "hammer",
      "chisel",
      "file",
      "workbench"
    ],
    "artisan tools"
  ],
  "cooking-kit": [
    "utensil maker",
    [
      "pot",
      "cooking-utensils"
    ],
    "cooking kit"
  ],
  "fishing-kit": [
    "net maker",
    [
      "net",
      "fishing-tools"
    ],
    "fishing kit"
  ],
  "disguise-kit": [
    "costumer",
    [
      "cloth",
      "dye",
      "mirror"
    ],
    "disguise kit"
  ],
  "writing-kit": [
    "scribe",
    [
      "paper",
      "ink",
      "quill"
    ],
    "writing kit"
  ],
  "gaming-set": [
    "woodworker",
    [
      "wood",
      "bone",
      "dye"
    ],
    "gaming set"
  ],
  "musical-instrument": [
    "instrument maker",
    [
      "wood",
      "cordage",
      "brass"
    ],
    "musical instrument"
  ],
  "medicinal-herbs": [
    "herbalist",
    [
      "herbs",
      "habitat",
      "storage"
    ],
    "medicinal herbs"
  ],
  "apothecary-stock": [
    "apothecary",
    [
      "medicinal-herbs",
      "vial",
      "scale"
    ],
    "apothecary stock"
  ],
  "scale": [
    "instrument maker",
    [
      "brass",
      "measuring-tools"
    ],
    "scale"
  ],
  "bandages": [
    "cloth worker",
    [
      "linen",
      "water"
    ],
    "bandages"
  ],
  "salve": [
    "apothecary",
    [
      "medicinal-herbs",
      "plant-oil",
      "container"
    ],
    "salve"
  ],
  "splint": [
    "healer",
    [
      "wood",
      "bandages"
    ],
    "splint"
  ],
  "medicine": [
    "apothecary",
    [
      "apothecary-stock",
      "water",
      "container"
    ],
    "medicine"
  ],
  "healer-kit": [
    "healer",
    [
      "bandages",
      "splint",
      "salve"
    ],
    "healer kit"
  ],
  "medical-care": [
    "healer",
    [
      "healer-kit",
      "water",
      "rest",
      "wages"
    ],
    "medical care"
  ],
  "midwifery": [
    "midwife",
    [
      "water",
      "bandages",
      "medical-care"
    ],
    "midwifery"
  ],
  "hospital": [
    "healer or institution",
    [
      "housing",
      "medical-care",
      "bed",
      "sanitation"
    ],
    "hospital"
  ],
  "quarantine": [
    "civic or household authority",
    [
      "housing",
      "food",
      "water",
      "sanitation"
    ],
    "quarantine"
  ],
  "burial": [
    "undertaker",
    [
      "land",
      "shovel",
      "cloth"
    ],
    "burial"
  ],
  "graveyard": [
    "cemetery steward",
    [
      "land",
      "burial"
    ],
    "graveyard"
  ],
  "mortuary": [
    "undertaker",
    [
      "housing",
      "water",
      "cloth"
    ],
    "mortuary"
  ],
  "clean-water": [
    "water steward",
    [
      "water",
      "filter",
      "fuel"
    ],
    "clean water"
  ],
  "filter": [
    "waterworker",
    [
      "sand",
      "cloth",
      "container"
    ],
    "filter"
  ],
  "waste-collection": [
    "waste worker",
    [
      "cart",
      "waste",
      "route"
    ],
    "waste collection"
  ],
  "refuse-site": [
    "waste steward",
    [
      "land",
      "waste"
    ],
    "refuse site"
  ],
  "drainage-service": [
    "waterworks crew",
    [
      "drain",
      "shovel",
      "wages"
    ],
    "drainage service"
  ],
  "grooming": [
    "barber",
    [
      "water",
      "soap",
      "knives"
    ],
    "grooming"
  ],
  "dentistry": [
    "healer or tooth worker",
    [
      "medical-care",
      "precision-tools"
    ],
    "dentistry"
  ],
  "medical-record": [
    "scribe or healer",
    [
      "paper",
      "ink",
      "ledger"
    ],
    "medical record"
  ],
  "paper": [
    "papermaker",
    [
      "plant-fiber",
      "water",
      "press"
    ],
    "paper"
  ],
  "plant-fiber": [
    "fiber processor",
    [
      "hemp-fiber",
      "flax"
    ],
    "plant fiber"
  ],
  "ink": [
    "ink maker",
    [
      "pigment",
      "water",
      "container"
    ],
    "ink"
  ],
  "pigment": [
    "pigment maker",
    [
      "mineral-deposit",
      "dye-plants"
    ],
    "pigment"
  ],
  "quill": [
    "quill maker",
    [
      "feathers",
      "sharpening"
    ],
    "quill"
  ],
  "book": [
    "bookbinder",
    [
      "paper",
      "thread",
      "leather"
    ],
    "book"
  ],
  "ledger": [
    "scribe or bookbinder",
    [
      "book",
      "ink"
    ],
    "ledger"
  ],
  "seal": [
    "engraver",
    [
      "wax",
      "die"
    ],
    "seal"
  ],
  "contract": [
    "scribe or advocate",
    [
      "paper",
      "ink",
      "authority"
    ],
    "contract"
  ],
  "weights-measures": [
    "market steward",
    [
      "scale",
      "measuring-tools",
      "authority"
    ],
    "weights measures"
  ],
  "money-changing": [
    "money changer",
    [
      "coin",
      "scale",
      "ledger"
    ],
    "money changing"
  ],
  "credit-service": [
    "lender or merchant",
    [
      "ledger",
      "contract",
      "authority"
    ],
    "credit service"
  ],
  "tax-collection": [
    "tax collector",
    [
      "ledger",
      "authority",
      "coin"
    ],
    "tax collection"
  ],
  "customs": [
    "customs official",
    [
      "ledger",
      "authority",
      "route"
    ],
    "customs"
  ],
  "guild": [
    "guild steward",
    [
      "workshop",
      "ledger",
      "authority"
    ],
    "guild"
  ],
  "apprenticeship": [
    "master artisan",
    [
      "workshop",
      "artisan-tools",
      "food"
    ],
    "apprenticeship"
  ],
  "merchant-house": [
    "merchant",
    [
      "warehouse",
      "ledger",
      "transport"
    ],
    "merchant house"
  ],
  "market-service": [
    "merchant",
    [
      "market",
      "storage",
      "weights-measures"
    ],
    "market service"
  ],
  "auction": [
    "auctioneer",
    [
      "market",
      "ledger",
      "authority"
    ],
    "auction"
  ],
  "pawn-service": [
    "pawnbroker",
    [
      "ledger",
      "lock",
      "scale"
    ],
    "pawn service"
  ],
  "trade-goods": [
    "merchant",
    [
      "storage",
      "transport",
      "market"
    ],
    "trade goods"
  ],
  "legal-service": [
    "advocate",
    [
      "contract",
      "ledger",
      "authority"
    ],
    "legal service"
  ],
  "court": [
    "magistrate",
    [
      "housing",
      "legal-service",
      "authority"
    ],
    "court"
  ],
  "jail": [
    "jailer",
    [
      "housing",
      "lock",
      "security",
      "food"
    ],
    "jail"
  ],
  "authority": [
    "recognized civic or customary institution",
    [],
    "authority"
  ],
  "public-record": [
    "clerk",
    [
      "ledger",
      "seal",
      "storage"
    ],
    "public record"
  ],
  "education": [
    "teacher",
    [
      "housing",
      "book",
      "wages"
    ],
    "education"
  ],
  "library": [
    "librarian",
    [
      "book",
      "shelf",
      "housing"
    ],
    "library"
  ],
  "school": [
    "teacher or institution",
    [
      "housing",
      "education"
    ],
    "school"
  ],
  "printing": [
    "printer",
    [
      "paper",
      "ink",
      "press"
    ],
    "printing"
  ],
  "news-service": [
    "town crier or printer",
    [
      "public-record",
      "messenger-service"
    ],
    "news service"
  ],
  "translation": [
    "interpreter",
    [
      "education",
      "wages"
    ],
    "translation"
  ],
  "scribe-service": [
    "scribe",
    [
      "writing-kit",
      "wages"
    ],
    "scribe service"
  ],
  "religious-service": [
    "clergy",
    [
      "shrine",
      "offerings"
    ],
    "religious service"
  ],
  "shrine": [
    "keeper or builder",
    [
      "housing",
      "offerings"
    ],
    "shrine"
  ],
  "offerings": [
    "household or congregation",
    [
      "food"
    ],
    "offerings"
  ],
  "temple": [
    "clergy or institution",
    [
      "housing",
      "shrine",
      "lighting"
    ],
    "temple"
  ],
  "charity": [
    "household or institution",
    [
      "food",
      "housing",
      "wages"
    ],
    "charity"
  ],
  "orphan-care": [
    "household or institution",
    [
      "food",
      "housing",
      "education"
    ],
    "orphan care"
  ],
  "elder-care": [
    "household or institution",
    [
      "food",
      "housing",
      "medical-care"
    ],
    "elder care"
  ],
  "household-service": [
    "household worker",
    [
      "wages",
      "food",
      "clothing"
    ],
    "household service"
  ],
  "entertainment": [
    "performer",
    [
      "musical-instrument",
      "venue",
      "wages"
    ],
    "entertainment"
  ],
  "venue": [
    "host or builder",
    [
      "housing",
      "lighting"
    ],
    "venue"
  ],
  "bath-service": [
    "bath keeper",
    [
      "public-bath",
      "soap",
      "wages"
    ],
    "bath service"
  ],
  "repair-service": [
    "artisan",
    [
      "repair-kit",
      "workshop",
      "wages"
    ],
    "repair service"
  ],
  "guard-service": [
    "watch authority",
    [
      "security",
      "equipment",
      "wages"
    ],
    "guard service"
  ],
  "military-supply": [
    "quartermaster",
    [
      "rations",
      "equipment",
      "transport",
      "storage"
    ],
    "military supply"
  ],
  "garrison": [
    "military authority",
    [
      "housing",
      "guard-service",
      "military-supply"
    ],
    "garrison"
  ],
  "courier-network": [
    "dispatch steward",
    [
      "messenger-service",
      "waystation",
      "ledger"
    ],
    "courier network"
  ],
  "undertaking": [
    "undertaker",
    [
      "burial",
      "mortuary",
      "wages"
    ],
    "undertaking"
  ],
  "arcane-training": [
    "tutor or academy",
    [
      "education",
      "book",
      "spell-research"
    ],
    "arcane training"
  ],
  "spell-research": [
    "arcanist",
    [
      "library",
      "writing-kit",
      "arcane-workspace"
    ],
    "spell research"
  ],
  "arcane-workspace": [
    "arcanist or institution",
    [
      "workshop",
      "lighting"
    ],
    "arcane workspace"
  ],
  "spell-service": [
    "qualified spellcaster",
    [
      "arcane-training",
      "spell-components",
      "rest"
    ],
    "spell service"
  ],
  "divine-service": [
    "qualified divine practitioner",
    [
      "religious-service",
      "rest"
    ],
    "divine service"
  ],
  "druidic-service": [
    "nature practitioner",
    [
      "habitat",
      "rest"
    ],
    "druidic service"
  ],
  "spell-components": [
    "component supplier",
    [
      "component-stock",
      "storage"
    ],
    "spell components"
  ],
  "component-stock": [
    "collector or merchant",
    [
      "medicinal-herbs",
      "gemstone",
      "animal-reagents"
    ],
    "component stock"
  ],
  "animal-reagents": [
    "licensed hunter or keeper",
    [
      "habitat",
      "animal-slaughter"
    ],
    "animal reagents"
  ],
  "arcane-focus": [
    "focus maker",
    [
      "wood",
      "cut-gem",
      "precision-tools"
    ],
    "arcane focus"
  ],
  "ritual-space": [
    "ritual keeper",
    [
      "housing",
      "lighting",
      "arcane-workspace"
    ],
    "ritual space"
  ],
  "ritual-service": [
    "ritual practitioner",
    [
      "ritual-space",
      "spell-service",
      "offerings"
    ],
    "ritual service"
  ],
  "alchemy-workshop": [
    "alchemist",
    [
      "workshop",
      "vial",
      "scale",
      "fuel",
      "water"
    ],
    "alchemy workshop"
  ],
  "alchemical-stock": [
    "alchemist",
    [
      "alchemy-workshop",
      "herbs",
      "mineral-deposit"
    ],
    "alchemical stock"
  ],
  "alchemical-remedy": [
    "alchemist",
    [
      "alchemical-stock",
      "vial"
    ],
    "alchemical remedy"
  ],
  "magical-ink": [
    "enchanter or alchemist",
    [
      "ink",
      "spell-components",
      "spell-service"
    ],
    "magical ink"
  ],
  "enchantment-service": [
    "enchanter",
    [
      "arcane-workspace",
      "spell-service",
      "spell-components"
    ],
    "enchantment service"
  ],
  "magic-scroll": [
    "scribe and enchanter",
    [
      "parchment",
      "magical-ink",
      "enchantment-service"
    ],
    "magic scroll"
  ],
  "magic-potion": [
    "potion brewer",
    [
      "alchemy-workshop",
      "vial",
      "spell-components",
      "spell-service"
    ],
    "magic potion"
  ],
  "magic-wand": [
    "wand maker",
    [
      "wood",
      "arcane-focus",
      "enchantment-service"
    ],
    "magic wand"
  ],
  "magic-staff": [
    "staff maker",
    [
      "staff",
      "arcane-focus",
      "enchantment-service"
    ],
    "magic staff"
  ],
  "magic-ring": [
    "jeweler and enchanter",
    [
      "jewelry",
      "enchantment-service"
    ],
    "magic ring"
  ],
  "magic-weapon": [
    "enchanter",
    [
      "masterwork-weapon",
      "enchantment-service"
    ],
    "magic weapon"
  ],
  "magic-armor": [
    "enchanter",
    [
      "masterwork-armor",
      "enchantment-service"
    ],
    "magic armor"
  ],
  "enchanted-garment": [
    "enchanter",
    [
      "clothing",
      "enchantment-service"
    ],
    "enchanted garment"
  ],
  "enchanted-light": [
    "enchanter",
    [
      "lamp",
      "enchantment-service"
    ],
    "enchanted light"
  ],
  "enchanted-tool": [
    "enchanter",
    [
      "artisan-tools",
      "enchantment-service"
    ],
    "enchanted tool"
  ],
  "magic-item-repair": [
    "enchanter",
    [
      "repair-service",
      "enchantment-service"
    ],
    "magic item repair"
  ],
  "magical-healing": [
    "qualified healer",
    [
      "divine-service",
      "spell-components"
    ],
    "magical healing"
  ],
  "magical-water": [
    "qualified caster",
    [
      "spell-service"
    ],
    "magical water"
  ],
  "magical-food": [
    "qualified caster",
    [
      "spell-service"
    ],
    "magical food"
  ],
  "magical-transport": [
    "qualified caster",
    [
      "spell-service",
      "arcane-focus"
    ],
    "magical transport"
  ],
  "magical-message": [
    "qualified caster",
    [
      "spell-service"
    ],
    "magical message"
  ],
  "magical-ward": [
    "ward keeper",
    [
      "ritual-service",
      "arcane-focus"
    ],
    "magical ward"
  ],
  "magical-identification": [
    "qualified caster",
    [
      "spell-service",
      "arcane-focus"
    ],
    "magical identification"
  ],
  "magical-cooling": [
    "qualified caster",
    [
      "enchantment-service"
    ],
    "magical cooling"
  ],
  "magical-sanitation": [
    "qualified caster",
    [
      "spell-service"
    ],
    "magical sanitation"
  ],
  "magical-construction": [
    "qualified caster",
    [
      "spell-service",
      "land"
    ],
    "magical construction"
  ],
  "magical-agriculture": [
    "nature practitioner",
    [
      "druidic-service",
      "land",
      "seed"
    ],
    "magical agriculture"
  ],
  "magical-workshop": [
    "magical artisan",
    [
      "arcane-workspace",
      "enchantment-service"
    ],
    "magical workshop"
  ],
  "construct-labor": [
    "construct maker",
    [
      "magical-workshop",
      "rare-metal",
      "spell-service"
    ],
    "construct labor"
  ],
  "construct-maintenance": [
    "construct specialist",
    [
      "construct-labor",
      "magic-item-repair"
    ],
    "construct maintenance"
  ],
  "familiar-care": [
    "keeper or caster",
    [
      "food",
      "water",
      "habitat"
    ],
    "familiar care"
  ],
  "monster-harvest": [
    "licensed hunter or scavenger",
    [
      "habitat",
      "transport",
      "storage"
    ],
    "monster harvest"
  ],
  "monster-reagent": [
    "component processor",
    [
      "monster-harvest",
      "alchemy-workshop"
    ],
    "monster reagent"
  ],
  "magical-beast-transport": [
    "beast keeper",
    [
      "pack-animal",
      "habitat",
      "animal-care"
    ],
    "magical beast transport"
  ],
  "animal-care": [
    "animal keeper",
    [
      "fodder",
      "water",
      "medical-care"
    ],
    "animal care"
  ],
  "arcane-academy": [
    "arcane institution",
    [
      "school",
      "library",
      "arcane-workspace"
    ],
    "arcane academy"
  ],
  "temple-infirmary": [
    "religious healer",
    [
      "temple",
      "medical-care",
      "magical-healing"
    ],
    "temple infirmary"
  ],
  "planar-trade": [
    "specialist merchant",
    [
      "trade-goods",
      "magical-transport",
      "authority"
    ],
    "planar trade"
  ],
  "adventuring-service": [
    "adventurer or expedition organizer",
    [
      "rations",
      "equipment",
      "guide-service"
    ],
    "adventuring service"
  ],
  "dungeon-salvage": [
    "salvager",
    [
      "adventuring-service",
      "transport",
      "storage"
    ],
    "dungeon salvage"
  ],
  "relic-restoration": [
    "restorer",
    [
      "magic-item-repair",
      "library",
      "precision-tools"
    ],
    "relic restoration"
  ],
  "exotic-hide": [
    "specialist tanner",
    [
      "monster-harvest",
      "tannins",
      "water"
    ],
    "exotic hide"
  ],
  "exotic-leather": [
    "specialist leatherworker",
    [
      "exotic-hide",
      "thread"
    ],
    "exotic leather"
  ],
  "rare-wood": [
    "specialist forester",
    [
      "habitat",
      "wood",
      "transport"
    ],
    "rare wood"
  ],
  "rare-crystal": [
    "specialist miner",
    [
      "mineral-deposit",
      "gemstone",
      "transport"
    ],
    "rare crystal"
  ],
  "ritual-permit": [
    "civic or religious authority",
    [
      "authority",
      "ledger"
    ],
    "ritual permit"
  ],
  "magic-regulation": [
    "civic or guild authority",
    [
      "ritual-permit",
      "public-record"
    ],
    "magic regulation"
  ],
  "magical-security": [
    "ward keeper",
    [
      "magical-ward",
      "guard-service"
    ],
    "magical security"
  ],
  "airship": [
    "fantasy shipwright",
    [
      "sailing-ship",
      "magical-lift",
      "shipyard"
    ],
    "airship"
  ],
  "magical-lift": [
    "qualified artificer",
    [
      "enchantment-service",
      "arcane-focus"
    ],
    "magical lift"
  ],
  "airship-port": [
    "port steward",
    [
      "dock",
      "magical-security",
      "authority"
    ],
    "airship port"
  ]
};
const occupations={
  "guard": {
    "work": "stand watch, patrol and hand over the post",
    "tools": [
      "equipment",
      "security"
    ],
    "contacts": [
      "supervisor or relieving watch",
      "food supplier",
      "equipment maintainer"
    ],
    "strain": "A missing replacement or delayed pay can make the next shift harder."
  },
  "woodcutter": {
    "work": "inspect the axe, cut and move timber",
    "tools": [
      "axe",
      "transport"
    ],
    "contacts": [
      "tool maintainer",
      "timber buyer",
      "carrier"
    ],
    "strain": "A damaged edge or inaccessible woodland can reduce the day's output."
  },
  "carpenter": {
    "work": "measure, cut, join and repair timber",
    "tools": [
      "timber",
      "saw",
      "fasteners"
    ],
    "contacts": [
      "sawyer",
      "toolmaker",
      "customer"
    ],
    "strain": "Missing fasteners or sound timber can delay jobs."
  },
  "smith": {
    "work": "prepare the forge, work stock and repair tools",
    "tools": [
      "forge",
      "iron",
      "fuel"
    ],
    "contacts": [
      "metal supplier",
      "fuel supplier",
      "customers"
    ],
    "strain": "Fuel or stock shortages may leave repairs waiting."
  },
  "miner": {
    "work": "inspect implements and extract or sort ore",
    "tools": [
      "mining-tools",
      "transport"
    ],
    "contacts": [
      "carrier",
      "smelter",
      "mine steward"
    ],
    "strain": "Unsafe access or broken tools can halt extraction."
  },
  "tanner": {
    "work": "sort hides, prepare tanning materials and tend batches",
    "tools": [
      "hide",
      "water",
      "tannins"
    ],
    "contacts": [
      "hide supplier",
      "water source steward",
      "cobbler"
    ],
    "strain": "Scarce water or spoiled hides can interrupt processing."
  },
  "weaver": {
    "work": "prepare yarn, tend the loom and weave cloth",
    "tools": [
      "yarn",
      "loom"
    ],
    "contacts": [
      "spinner",
      "tailor",
      "cloth merchant"
    ],
    "strain": "A broken loom or delayed fiber supply can stop work."
  },
  "tailor": {
    "work": "measure, cut, stitch and mend garments",
    "tools": [
      "cloth",
      "thread",
      "needle"
    ],
    "contacts": [
      "weaver",
      "customer",
      "needle supplier"
    ],
    "strain": "Thread and cloth quality constrain repairs."
  },
  "fletcher": {
    "work": "prepare shafts, fit fletching and attach points",
    "tools": [
      "shaft",
      "fletching",
      "arrowhead",
      "binding"
    ],
    "contacts": [
      "woodworker",
      "feather supplier",
      "point maker"
    ],
    "strain": "A missing component can leave arrows unfinished."
  },
  "farmer": {
    "work": "tend crops, maintain implements and plan harvest or storage",
    "tools": [
      "land",
      "seed",
      "farm-tools",
      "water"
    ],
    "contacts": [
      "miller",
      "household",
      "tool maintainer"
    ],
    "strain": "Season and water availability govern field work."
  },
  "fisher": {
    "work": "check gear, fish when conditions permit and handle the catch",
    "tools": [
      "fishing-tools",
      "water-source",
      "transport"
    ],
    "contacts": [
      "gear maker",
      "buyer",
      "household"
    ],
    "strain": "Bad weather or damaged gear may prevent a trip."
  },
  "baker": {
    "work": "prepare dough, manage heat and bake or distribute bread",
    "tools": [
      "flour",
      "fuel",
      "water"
    ],
    "contacts": [
      "miller",
      "fuel supplier",
      "customer"
    ],
    "strain": "Fuel or flour shortages can limit baking."
  },
  "resident": {
    "work": "manage household needs and stated obligations",
    "tools": [],
    "contacts": [
      "household member or neighbor",
      "food supplier"
    ],
    "strain": "Work, care and access to necessities can compete for time."
  },
  "miller": {
    "work": "grind grain, check the mill and manage the flour queue",
    "tools": [
      "grain",
      "mill",
      "flour"
    ],
    "contacts": [
      "farmer",
      "baker",
      "millwright"
    ],
    "strain": "Mill damage or grain delays can stop production."
  },
  "millwright": {
    "work": "inspect machinery, repair drive parts and fit timber or stone components",
    "tools": [
      "mill",
      "water-wheel",
      "precision-tools"
    ],
    "contacts": [
      "miller",
      "carpenter",
      "smith"
    ],
    "strain": "Water or wind conditions and spare parts constrain work."
  },
  "shepherd": {
    "work": "move the flock, inspect animals and arrange shearing",
    "tools": [
      "sheep",
      "fodder",
      "shears"
    ],
    "contacts": [
      "spinner",
      "herder",
      "land steward"
    ],
    "strain": "Grazing access and animal illness affect the flock."
  },
  "herder": {
    "work": "tend livestock and manage fodder and watering",
    "tools": [
      "livestock",
      "fodder",
      "water"
    ],
    "contacts": [
      "butcher",
      "land steward",
      "animal keeper"
    ],
    "strain": "Pasture and water shortages create extra work."
  },
  "beekeeper": {
    "work": "inspect hives and handle honey and wax",
    "tools": [
      "hive",
      "bees",
      "container"
    ],
    "contacts": [
      "chandler",
      "food vendor",
      "grower"
    ],
    "strain": "Weather and forage affect the harvest."
  },
  "gardener": {
    "work": "tend beds, water plants and collect produce",
    "tools": [
      "vegetables",
      "compost",
      "water"
    ],
    "contacts": [
      "market vendor",
      "household",
      "seed supplier"
    ],
    "strain": "Seasons and water availability limit output."
  },
  "orchard-keeper": {
    "work": "prune trees, inspect fruit and plan harvest",
    "tools": [
      "orchard",
      "fruit",
      "farm-tools"
    ],
    "contacts": [
      "fruit buyer",
      "carrier",
      "gardener"
    ],
    "strain": "Frost or damaged trees reduce the harvest."
  },
  "poultry-keeper": {
    "work": "feed birds, gather eggs and maintain housing",
    "tools": [
      "poultry",
      "eggs",
      "fodder"
    ],
    "contacts": [
      "fletcher",
      "butcher",
      "feed supplier"
    ],
    "strain": "Disease and feed costs can reduce eggs and feathers."
  },
  "dairy-worker": {
    "work": "handle milk, clean vessels and prepare dairy goods",
    "tools": [
      "milk",
      "cheese",
      "butter"
    ],
    "contacts": [
      "herder",
      "food vendor",
      "potter"
    ],
    "strain": "Spoilage and water shortages restrict production."
  },
  "butcher": {
    "work": "prepare and distribute meat and recover usable byproducts",
    "tools": [
      "animal-slaughter",
      "meat",
      "hide"
    ],
    "contacts": [
      "herder",
      "tanner",
      "cook"
    ],
    "strain": "Livestock supply and sanitation determine safe output."
  },
  "hunter": {
    "work": "maintain gear, seek game and process the catch",
    "tools": [
      "hunting-gear",
      "game",
      "habitat"
    ],
    "contacts": [
      "fletcher",
      "tanner",
      "land steward"
    ],
    "strain": "Access and season affect hunting opportunities."
  },
  "forager": {
    "work": "seek usable plants and preserve the collection",
    "tools": [
      "forage",
      "herbs",
      "storage"
    ],
    "contacts": [
      "herbalist",
      "cook",
      "land steward"
    ],
    "strain": "Season and access limit available plants."
  },
  "brewer": {
    "work": "prepare batches, tend fermentation and clean vessels",
    "tools": [
      "beer",
      "barley",
      "barrel"
    ],
    "contacts": [
      "farmer",
      "cooper",
      "innkeeper"
    ],
    "strain": "Grain, clean water and vessels limit brewing."
  },
  "vintner": {
    "work": "tend grapes, supervise fermentation and store wine",
    "tools": [
      "grapes",
      "wine",
      "barrel"
    ],
    "contacts": [
      "grower",
      "cooper",
      "merchant"
    ],
    "strain": "Harvest fluctuations affect supply."
  },
  "cook": {
    "work": "prepare meals, manage provisions and clean the kitchen",
    "tools": [
      "meal-service",
      "kitchen",
      "food"
    ],
    "contacts": [
      "baker",
      "butcher",
      "water carrier"
    ],
    "strain": "Fuel or food shortages change the menu."
  },
  "innkeeper": {
    "work": "arrange rooms, meals, cleaning and guest services",
    "tools": [
      "inn",
      "meal-service",
      "bed"
    ],
    "contacts": [
      "cook",
      "stable keeper",
      "merchant"
    ],
    "strain": "Travel interruptions affect occupancy and provisions."
  },
  "fishmonger": {
    "work": "sort the catch, preserve stock and sell fish",
    "tools": [
      "fish-market",
      "fish",
      "storage"
    ],
    "contacts": [
      "fisher",
      "carrier",
      "cook"
    ],
    "strain": "Perishability and weather restrict trade."
  },
  "cooper": {
    "work": "shape staves, fit hoops and repair barrels",
    "tools": [
      "barrel",
      "timber",
      "hoops"
    ],
    "contacts": [
      "brewer",
      "smith",
      "carrier"
    ],
    "strain": "Sound timber and hoops constrain orders."
  },
  "potter": {
    "work": "prepare clay, form vessels and tend the kiln",
    "tools": [
      "clay",
      "kiln",
      "container"
    ],
    "contacts": [
      "clay digger",
      "fuel supplier",
      "merchant"
    ],
    "strain": "Fuel and kiln failures delay batches."
  },
  "brickmaker": {
    "work": "prepare clay, form bricks and manage firing",
    "tools": [
      "brick",
      "kiln",
      "fuel"
    ],
    "contacts": [
      "mason",
      "fuel supplier",
      "carrier"
    ],
    "strain": "Weather and kiln capacity limit output."
  },
  "mason": {
    "work": "dress stone, lay walls and repair foundations",
    "tools": [
      "cut-stone",
      "mortar",
      "chisel"
    ],
    "contacts": [
      "quarry worker",
      "builder",
      "carrier"
    ],
    "strain": "Transport and binder shortages delay building."
  },
  "quarry-worker": {
    "work": "inspect stone, extract blocks and move them",
    "tools": [
      "stone",
      "mining-tools",
      "transport"
    ],
    "contacts": [
      "mason",
      "carrier",
      "toolmaker"
    ],
    "strain": "Unsafe faces or broken tools stop work."
  },
  "roofer": {
    "work": "inspect roof frames, fit coverings and mend leaks",
    "tools": [
      "roofing",
      "roof-tile",
      "ladder"
    ],
    "contacts": [
      "carpenter",
      "tiler",
      "household"
    ],
    "strain": "Weather determines safe work windows."
  },
  "glazier": {
    "work": "fit and repair glazing",
    "tools": [
      "window",
      "glass",
      "precision-tools"
    ],
    "contacts": [
      "glassmaker",
      "carpenter",
      "customer"
    ],
    "strain": "Broken panes require replacement stock."
  },
  "glassmaker": {
    "work": "prepare batch materials, tend the kiln and finish pieces",
    "tools": [
      "glass",
      "glass-sand",
      "kiln"
    ],
    "contacts": [
      "sand collector",
      "fuel supplier",
      "glazier"
    ],
    "strain": "Fuel and heat control constrain output."
  },
  "charcoal-burner": {
    "work": "collect suitable wood and manage charcoal batches",
    "tools": [
      "charcoal",
      "wood",
      "kiln"
    ],
    "contacts": [
      "woodcutter",
      "smith",
      "land steward"
    ],
    "strain": "Wood access and weather influence production."
  },
  "smelter": {
    "work": "sort feedstock, tend the furnace and prepare metal stock",
    "tools": [
      "iron",
      "ore",
      "furnace"
    ],
    "contacts": [
      "miner",
      "charcoal burner",
      "smith"
    ],
    "strain": "Ore and fuel supplies control production."
  },
  "founder": {
    "work": "prepare moulds, cast stock and finish components",
    "tools": [
      "cast-metal",
      "mould",
      "furnace"
    ],
    "contacts": [
      "smelter",
      "toolmaker",
      "customer"
    ],
    "strain": "Furnace and mould condition affect batches."
  },
  "armorer": {
    "work": "fit protective equipment and replace damaged pieces",
    "tools": [
      "plate-armor",
      "mail-armor",
      "precision-tools"
    ],
    "contacts": [
      "smith",
      "tanner",
      "quartermaster"
    ],
    "strain": "Metal and fitting work require time and stock."
  },
  "bladesmith": {
    "work": "shape and finish edged tools and blades",
    "tools": [
      "steel",
      "forge",
      "sharpening"
    ],
    "contacts": [
      "smelter",
      "leatherworker",
      "customer"
    ],
    "strain": "Suitable stock and tool maintenance constrain work."
  },
  "locksmith": {
    "work": "fit mechanisms and repair locks and keys",
    "tools": [
      "lock",
      "key",
      "lock-tools"
    ],
    "contacts": [
      "smith",
      "carpenter",
      "customer"
    ],
    "strain": "Precision stock and tools are essential."
  },
  "farrier": {
    "work": "inspect hooves and maintain working animal shoes",
    "tools": [
      "horseshoe",
      "forge",
      "horse-care"
    ],
    "contacts": [
      "stable keeper",
      "smith",
      "carrier"
    ],
    "strain": "Animal condition and shoe stock affect work."
  },
  "jeweler": {
    "work": "inspect stones, prepare settings and finish jewelry",
    "tools": [
      "jewelry",
      "cut-gem",
      "precision-tools"
    ],
    "contacts": [
      "lapidary",
      "refiner",
      "merchant"
    ],
    "strain": "High-value stock and security influence business."
  },
  "lapidary": {
    "work": "sort stones and finish suitable gems",
    "tools": [
      "gemstone",
      "abrasive",
      "water"
    ],
    "contacts": [
      "miner",
      "jeweler",
      "merchant"
    ],
    "strain": "Stone quality and abrasive supply limit output."
  },
  "spinner": {
    "work": "prepare fiber and spin yarn or thread",
    "tools": [
      "wool",
      "spindle",
      "yarn"
    ],
    "contacts": [
      "shepherd",
      "weaver",
      "tailor"
    ],
    "strain": "Fiber availability and equipment condition matter."
  },
  "dyer": {
    "work": "prepare cloth batches, manage colors and finish fabric",
    "tools": [
      "dyed-cloth",
      "dye",
      "mordant"
    ],
    "contacts": [
      "weaver",
      "grower",
      "tailor"
    ],
    "strain": "Water and colorant quality affect output."
  },
  "cobbler": {
    "work": "fit footwear, mend seams and replace worn soles",
    "tools": [
      "boots",
      "leather",
      "needle"
    ],
    "contacts": [
      "tanner",
      "tailor",
      "customer"
    ],
    "strain": "Leather stock and wear patterns dictate repairs."
  },
  "saddler": {
    "work": "fit and repair saddles and harnesses",
    "tools": [
      "saddle",
      "harness",
      "leather"
    ],
    "contacts": [
      "farrier",
      "tanner",
      "carrier"
    ],
    "strain": "Animal fit and leather condition are important."
  },
  "ropemaker": {
    "work": "prepare fiber and twist usable cordage",
    "tools": [
      "rope",
      "hemp-fiber",
      "spindle"
    ],
    "contacts": [
      "fiber grower",
      "shipwright",
      "carrier"
    ],
    "strain": "Fiber quality and damp storage reduce reliability."
  },
  "sailmaker": {
    "work": "cut canvas, stitch sails and mend damage",
    "tools": [
      "sail",
      "sailcloth",
      "thread"
    ],
    "contacts": [
      "weaver",
      "rigger",
      "shipwright"
    ],
    "strain": "Weather and fabric supply govern work."
  },
  "chandler": {
    "work": "prepare candles, lamps and lighting stock",
    "tools": [
      "candle",
      "wax",
      "wicks"
    ],
    "contacts": [
      "beekeeper",
      "spinner",
      "merchant"
    ],
    "strain": "Wax and fuel supplies affect prices and availability."
  },
  "basketmaker": {
    "work": "prepare reeds and weave containers",
    "tools": [
      "basket",
      "reeds",
      "cordage"
    ],
    "contacts": [
      "reed cutter",
      "market vendor",
      "household"
    ],
    "strain": "Seasonal reeds and drying conditions matter."
  },
  "wheelwright": {
    "work": "shape and fit wheels and repair vehicle components",
    "tools": [
      "wheel",
      "axle",
      "hoops"
    ],
    "contacts": [
      "cartwright",
      "smith",
      "carrier"
    ],
    "strain": "Sound wood and hardware limit repairs."
  },
  "cartwright": {
    "work": "assemble and repair carts and wagons",
    "tools": [
      "cart",
      "wagon",
      "wheel"
    ],
    "contacts": [
      "wheelwright",
      "smith",
      "carrier"
    ],
    "strain": "Damaged running gear can disrupt transport."
  },
  "shipwright": {
    "work": "inspect hulls, fit planks and coordinate repairs",
    "tools": [
      "sailing-ship",
      "shipyard",
      "caulking"
    ],
    "contacts": [
      "sailmaker",
      "smith",
      "carpenter"
    ],
    "strain": "Timber, dock space and weather affect work."
  },
  "boatwright": {
    "work": "build and repair smaller watercraft",
    "tools": [
      "boat",
      "oar",
      "caulking"
    ],
    "contacts": [
      "woodcutter",
      "smith",
      "fisher"
    ],
    "strain": "Timber and sealing materials constrain output."
  },
  "ferryman": {
    "work": "check the boat and carry passengers across water",
    "tools": [
      "ferry-service",
      "boat",
      "route"
    ],
    "contacts": [
      "boatwright",
      "traveler",
      "water steward"
    ],
    "strain": "Water conditions may suspend service."
  },
  "carrier": {
    "work": "load goods, care for transport and complete deliveries",
    "tools": [
      "freight-service",
      "wagon",
      "route"
    ],
    "contacts": [
      "merchant",
      "farrier",
      "warehouse keeper"
    ],
    "strain": "Road damage and animal illness can delay deliveries."
  },
  "courier": {
    "work": "collect messages and travel between destinations",
    "tools": [
      "messenger-service",
      "route",
      "waystation"
    ],
    "contacts": [
      "scribe",
      "merchant",
      "route keeper"
    ],
    "strain": "Weather and route closures delay correspondence."
  },
  "guide": {
    "work": "plan routes and lead travelers through known terrain",
    "tools": [
      "guide-service",
      "maps",
      "rations"
    ],
    "contacts": [
      "traveler",
      "carrier",
      "land steward"
    ],
    "strain": "Access restrictions and hazards change routes."
  },
  "navigator": {
    "work": "observe conditions, check charts and coordinate travel",
    "tools": [
      "navigation",
      "compass",
      "maps"
    ],
    "contacts": [
      "cartographer",
      "ship captain",
      "guide"
    ],
    "strain": "Poor visibility or outdated charts complicate travel."
  },
  "cartographer": {
    "work": "survey features and revise maps",
    "tools": [
      "maps",
      "survey",
      "writing-kit"
    ],
    "contacts": [
      "guide",
      "navigator",
      "authority"
    ],
    "strain": "Access and incomplete information constrain maps."
  },
  "warehouse-keeper": {
    "work": "receive, store and issue goods while maintaining records",
    "tools": [
      "warehouse-service",
      "ledger",
      "storage"
    ],
    "contacts": [
      "carrier",
      "merchant",
      "guard"
    ],
    "strain": "Spoilage and inaccurate records create losses."
  },
  "merchant": {
    "work": "inspect stock, negotiate purchases and arrange deliveries",
    "tools": [
      "trade-goods",
      "market-service",
      "ledger"
    ],
    "contacts": [
      "carrier",
      "producer",
      "customer"
    ],
    "strain": "Disrupted routes or credit affect available stock."
  },
  "money-changer": {
    "work": "inspect currency and maintain exchange records",
    "tools": [
      "money-changing",
      "coin",
      "scale"
    ],
    "contacts": [
      "merchant",
      "mint worker",
      "clerk"
    ],
    "strain": "Coin quality and liquidity affect transactions."
  },
  "tax-collector": {
    "work": "review obligations and record collections",
    "tools": [
      "tax-collection",
      "ledger",
      "authority"
    ],
    "contacts": [
      "clerk",
      "merchant",
      "magistrate"
    ],
    "strain": "Disputes and weak records complicate collections."
  },
  "clerk": {
    "work": "maintain records, prepare documents and reconcile entries",
    "tools": [
      "public-record",
      "ledger",
      "writing-kit"
    ],
    "contacts": [
      "scribe",
      "magistrate",
      "merchant"
    ],
    "strain": "Missing records or paper disrupt administration."
  },
  "scribe": {
    "work": "prepare correspondence, copy texts and maintain supplies",
    "tools": [
      "scribe-service",
      "writing-kit",
      "paper"
    ],
    "contacts": [
      "papermaker",
      "bookbinder",
      "clerk"
    ],
    "strain": "Ink, paper and literacy demand determine workload."
  },
  "bookbinder": {
    "work": "assemble pages, stitch bindings and repair books",
    "tools": [
      "book",
      "paper",
      "leather"
    ],
    "contacts": [
      "scribe",
      "papermaker",
      "librarian"
    ],
    "strain": "Paper and cover materials limit production."
  },
  "librarian": {
    "work": "catalog texts, manage access and supervise preservation",
    "tools": [
      "library",
      "book",
      "ledger"
    ],
    "contacts": [
      "scribe",
      "teacher",
      "bookbinder"
    ],
    "strain": "Moisture and missing copies threaten holdings."
  },
  "teacher": {
    "work": "prepare lessons, instruct learners and maintain materials",
    "tools": [
      "education",
      "school",
      "book"
    ],
    "contacts": [
      "household",
      "scribe",
      "school steward"
    ],
    "strain": "Attendance and resources shape instruction."
  },
  "magistrate": {
    "work": "hear disputes, examine records and coordinate legal decisions",
    "tools": [
      "court",
      "legal-service",
      "public-record"
    ],
    "contacts": [
      "clerk",
      "advocate",
      "guard"
    ],
    "strain": "Conflicting claims and limited records complicate decisions."
  },
  "advocate": {
    "work": "review contracts and advise clients",
    "tools": [
      "legal-service",
      "contract",
      "ledger"
    ],
    "contacts": [
      "magistrate",
      "scribe",
      "client"
    ],
    "strain": "Access to documents and law governs advice."
  },
  "priest": {
    "work": "maintain religious observances and serve congregants",
    "tools": [
      "religious-service",
      "temple",
      "offerings"
    ],
    "contacts": [
      "congregation",
      "caretaker",
      "healer"
    ],
    "strain": "Community needs and resources shape obligations."
  },
  "healer": {
    "work": "assess patients and arrange treatment and recovery",
    "tools": [
      "medical-care",
      "healer-kit",
      "medicine"
    ],
    "contacts": [
      "apothecary",
      "household",
      "water steward"
    ],
    "strain": "Medicine, rest and access constrain care."
  },
  "herbalist": {
    "work": "identify, gather and preserve useful herbs",
    "tools": [
      "medicinal-herbs",
      "herbs",
      "storage"
    ],
    "contacts": [
      "forager",
      "apothecary",
      "healer"
    ],
    "strain": "Season and access affect usable stock."
  },
  "apothecary": {
    "work": "inspect supplies and prepare remedies",
    "tools": [
      "apothecary-stock",
      "medicine",
      "scale"
    ],
    "contacts": [
      "herbalist",
      "healer",
      "glassmaker"
    ],
    "strain": "Ingredient quality and storage affect availability."
  },
  "midwife": {
    "work": "prepare supplies and attend household care needs",
    "tools": [
      "midwifery",
      "bandages",
      "water"
    ],
    "contacts": [
      "healer",
      "household",
      "apothecary"
    ],
    "strain": "Travel access and clean supplies matter."
  },
  "undertaker": {
    "work": "prepare burial arrangements and maintain records",
    "tools": [
      "undertaking",
      "mortuary",
      "burial"
    ],
    "contacts": [
      "clergy",
      "household",
      "land steward"
    ],
    "strain": "Land access and community customs shape arrangements."
  },
  "barber": {
    "work": "provide grooming and maintain clean implements",
    "tools": [
      "grooming",
      "soap",
      "knives"
    ],
    "contacts": [
      "water carrier",
      "customer",
      "cutler"
    ],
    "strain": "Clean water and maintained tools are needed."
  },
  "launderer": {
    "work": "collect, wash, dry and return clothing",
    "tools": [
      "laundry",
      "water",
      "soap"
    ],
    "contacts": [
      "household",
      "soap maker",
      "water carrier"
    ],
    "strain": "Water, fuel and drying weather govern throughput."
  },
  "water-carrier": {
    "work": "collect and distribute water and maintain vessels",
    "tools": [
      "water",
      "container",
      "transport"
    ],
    "contacts": [
      "well steward",
      "household",
      "bath keeper"
    ],
    "strain": "Source access and container damage limit deliveries."
  },
  "waste-worker": {
    "work": "collect refuse and maintain disposal routes",
    "tools": [
      "waste-collection",
      "refuse-site",
      "cart"
    ],
    "contacts": [
      "household",
      "authority",
      "carrier"
    ],
    "strain": "Blocked routes and unsafe disposal increase workload."
  },
  "performer": {
    "work": "rehearse, maintain equipment and entertain audiences",
    "tools": [
      "entertainment",
      "musical-instrument",
      "venue"
    ],
    "contacts": [
      "innkeeper",
      "instrument maker",
      "audience"
    ],
    "strain": "Venue access and audience demand affect work."
  },
  "quartermaster": {
    "work": "inventory supplies, arrange deliveries and issue equipment",
    "tools": [
      "military-supply",
      "ledger",
      "storage"
    ],
    "contacts": [
      "merchant",
      "armorer",
      "guard"
    ],
    "strain": "Losses and delivery delays constrain readiness."
  },
  "alchemist": {
    "work": "maintain the workshop and prepare reagents or remedies",
    "tools": [
      "alchemy-workshop",
      "alchemical-stock",
      "vial"
    ],
    "contacts": [
      "glassmaker",
      "herbalist",
      "miner"
    ],
    "strain": "Ingredients, qualified labor and facilities limit output."
  },
  "enchanter": {
    "work": "prepare appropriate materials and perform authorized enchantment work",
    "tools": [
      "enchantment-service",
      "arcane-workspace",
      "spell-components"
    ],
    "contacts": [
      "component supplier",
      "artisan",
      "qualified caster"
    ],
    "strain": "Spell access and scarce components constrain work."
  },
  "wizard": {
    "work": "study, prepare and perform permitted magical services",
    "tools": [
      "arcane-training",
      "spell-service",
      "spell-research"
    ],
    "contacts": [
      "scribe",
      "component supplier",
      "client"
    ],
    "strain": "Training, resources and capacity limit service."
  },
  "druid": {
    "work": "maintain relationships with the environment and provide permitted services",
    "tools": [
      "druidic-service",
      "habitat",
      "magical-agriculture"
    ],
    "contacts": [
      "land steward",
      "herbalist",
      "community"
    ],
    "strain": "Ecological conditions and obligations affect availability."
  },
  "magical-healer": {
    "work": "prepare and provide permitted magical care",
    "tools": [
      "magical-healing",
      "temple-infirmary",
      "rest"
    ],
    "contacts": [
      "healer",
      "clergy",
      "component supplier"
    ],
    "strain": "Access, capacity and eligibility must be verified."
  },
  "artificer": {
    "work": "maintain magical workshop and develop enchanted objects",
    "tools": [
      "magical-workshop",
      "enchanted-tool",
      "precision-tools"
    ],
    "contacts": [
      "enchanter",
      "smith",
      "component supplier"
    ],
    "strain": "Specialist labor and inputs constrain production."
  },
  "beast-keeper": {
    "work": "feed, inspect and manage working beasts",
    "tools": [
      "animal-care",
      "habitat",
      "magical-beast-transport"
    ],
    "contacts": [
      "healer",
      "carrier",
      "land steward"
    ],
    "strain": "Animal welfare, feed and housing constrain service."
  },
  "salvager": {
    "work": "recover, sort and transport usable objects",
    "tools": [
      "dungeon-salvage",
      "scrap-metal",
      "storage"
    ],
    "contacts": [
      "merchant",
      "repair artisan",
      "guide"
    ],
    "strain": "Hazards and uncertain ownership affect recovery."
  },
  "ward-keeper": {
    "work": "inspect and maintain authorized magical protections",
    "tools": [
      "magical-ward",
      "magical-security",
      "ritual-space"
    ],
    "contacts": [
      "enchanter",
      "guard",
      "authority"
    ],
    "strain": "Maintenance, access and qualified practitioners constrain protection."
  },
  "airshipwright": {
    "work": "inspect hull and lift systems and coordinate dock repair",
    "tools": [
      "airship",
      "magical-lift",
      "shipyard"
    ],
    "contacts": [
      "shipwright",
      "enchanter",
      "port steward"
    ],
    "strain": "Specialist lift maintenance and berth availability constrain service."
  }
};
const productionVariants={
  "food": {
    "rice-staple": [
      "household or rice supplier",
      [
        "rice",
        "water",
        "fuel"
      ]
    ],
    "root-staple": [
      "household or root grower",
      [
        "root-crops",
        "water",
        "fuel"
      ]
    ],
    "fish-staple": [
      "fishing household",
      [
        "fish",
        "fuel",
        "water"
      ]
    ],
    "maize-staple": [
      "household",
      [
        "maize",
        "water",
        "fuel"
      ]
    ],
    "magically-provisioned": [
      "qualified magical provider",
      [
        "magical-food"
      ]
    ]
  },
  "fuel": {
    "charcoal": [
      "charcoal burner",
      [
        "charcoal"
      ]
    ],
    "coal": [
      "coal merchant",
      [
        "coal",
        "transport"
      ]
    ],
    "dung": [
      "stock keeper",
      [
        "manure",
        "dry-fiber"
      ]
    ]
  },
  "water": {
    "well": [
      "well keeper",
      [
        "well",
        "bucket"
      ]
    ],
    "cistern": [
      "water steward",
      [
        "cistern",
        "container"
      ]
    ],
    "aqueduct": [
      "waterworks steward",
      [
        "aqueduct",
        "container"
      ]
    ],
    "magical": [
      "qualified caster",
      [
        "magical-water"
      ]
    ]
  },
  "iron": {
    "recycled": [
      "smith or recycler",
      [
        "scrap-metal",
        "forge"
      ]
    ]
  },
  "fasteners": {
    "wood-pegs": [
      "woodworker",
      [
        "pegs"
      ]
    ],
    "lashing": [
      "rope maker",
      [
        "rope"
      ]
    ],
    "riveted": [
      "smith",
      [
        "rivet"
      ]
    ]
  },
  "roofing": {
    "tile": [
      "roofer",
      [
        "roof-tile"
      ]
    ],
    "shingle": [
      "roofer",
      [
        "wood-shingle"
      ]
    ],
    "canvas": [
      "tentmaker",
      [
        "canvas",
        "rope"
      ]
    ]
  },
  "housing": {
    "stone": [
      "builder",
      [
        "stone-house"
      ]
    ],
    "timber": [
      "builder",
      [
        "timber-house"
      ]
    ],
    "wattle": [
      "builder",
      [
        "wattle-wall",
        "roofing"
      ]
    ],
    "mud-brick": [
      "builder",
      [
        "mud-brick",
        "roofing"
      ]
    ],
    "tent": [
      "tentmaker or household",
      [
        "tent"
      ]
    ],
    "magical": [
      "qualified caster",
      [
        "magical-construction"
      ]
    ]
  },
  "yarn": {
    "linen": [
      "spinner",
      [
        "linen-yarn"
      ]
    ],
    "cotton": [
      "spinner",
      [
        "cotton-yarn"
      ]
    ],
    "silk": [
      "spinner",
      [
        "silk-yarn"
      ]
    ]
  },
  "cloth": {
    "linen": [
      "weaver",
      [
        "linen"
      ]
    ],
    "cotton": [
      "weaver",
      [
        "cotton-cloth"
      ]
    ],
    "silk": [
      "weaver",
      [
        "silk-cloth"
      ]
    ],
    "felt": [
      "felt maker",
      [
        "felt"
      ]
    ]
  },
  "needle": {
    "bone": [
      "bone worker",
      [
        "bone",
        "sharpening"
      ]
    ],
    "wood": [
      "woodworker",
      [
        "wood",
        "sharpening"
      ]
    ]
  },
  "hide": {
    "hunted": [
      "hunter",
      [
        "game"
      ]
    ],
    "exotic": [
      "specialist hunter",
      [
        "monster-harvest"
      ]
    ]
  },
  "feathers": {
    "wild": [
      "bird hunter or collector",
      [
        "habitat",
        "seasonal-access"
      ]
    ]
  },
  "arrowhead": {
    "stone": [
      "stoneworker",
      [
        "flint",
        "sharpening"
      ]
    ],
    "bone": [
      "bone worker",
      [
        "bone",
        "sharpening"
      ]
    ],
    "bronze": [
      "founder",
      [
        "bronze",
        "mould"
      ]
    ]
  },
  "transport": {
    "caravan": [
      "caravan organizer",
      [
        "caravan"
      ]
    ],
    "river": [
      "boat operator",
      [
        "boat",
        "route"
      ]
    ],
    "sea": [
      "ship operator",
      [
        "sailing-ship",
        "route"
      ]
    ],
    "pack": [
      "carrier",
      [
        "pack-animal",
        "route"
      ]
    ],
    "magical": [
      "qualified caster",
      [
        "magical-transport"
      ]
    ]
  },
  "mill": {
    "hand": [
      "miller or household",
      [
        "handmill"
      ]
    ],
    "water": [
      "millwright",
      [
        "water-wheel",
        "stone",
        "timber"
      ]
    ],
    "wind": [
      "millwright",
      [
        "windmill",
        "stone"
      ]
    ]
  },
  "lighting": {
    "oil": [
      "lamp maker",
      [
        "lamp"
      ]
    ],
    "torch": [
      "torch maker",
      [
        "torch"
      ]
    ],
    "magical": [
      "enchanter",
      [
        "enchanted-light"
      ]
    ]
  },
  "health": {
    "medical": [
      "healer",
      [
        "medical-care",
        "clean-water",
        "food"
      ]
    ],
    "magical": [
      "qualified healer",
      [
        "magical-healing",
        "food",
        "rest"
      ]
    ]
  },
  "sanitation": {
    "sewer": [
      "civic waterworks",
      [
        "sewer",
        "water-source"
      ]
    ],
    "household": [
      "household",
      [
        "latrine",
        "waste-collection"
      ]
    ],
    "magical": [
      "qualified caster",
      [
        "magical-sanitation"
      ]
    ]
  },
  "container": {
    "wood": [
      "cooper",
      [
        "barrel"
      ]
    ],
    "glass": [
      "glassmaker",
      [
        "glass"
      ]
    ],
    "leather": [
      "leatherworker",
      [
        "waterskin"
      ]
    ]
  },
  "security": {
    "watch": [
      "watch authority",
      [
        "guard-service",
        "wages",
        "equipment"
      ]
    ],
    "ward": [
      "ward keeper",
      [
        "magical-security"
      ]
    ]
  },
  "storage": {
    "cold": [
      "storekeeper",
      [
        "cold-store"
      ]
    ],
    "magical-cold": [
      "storekeeper",
      [
        "magical-cooling",
        "warehouse"
      ]
    ]
  },
  "clothing": {
    "leather": [
      "leatherworker",
      [
        "leather",
        "thread",
        "needle"
      ]
    ],
    "enchanted": [
      "enchanter",
      [
        "enchanted-garment"
      ]
    ]
  }
};
const occupationAliases={
  "blacksmith": "smith",
  "metal-smith": "smith",
  "woodworker": "carpenter",
  "wood-cutter": "woodcutter",
  "fisherman": "fisher",
  "fisherwoman": "fisher",
  "fisher-person": "fisher",
  "metalworker": "smith",
  "weaver": "weaver",
  "flax-spinner": "spinner",
  "leatherworker": "cobbler",
  "shoemaker": "cobbler",
  "town-guard": "guard",
  "watchman": "guard",
  "watchwoman": "guard",
  "watch-guard": "guard",
  "merchant-trader": "merchant",
  "trader": "merchant",
  "clothier": "tailor",
  "stonemason": "mason",
  "ship-builder": "shipwright",
  "boat-builder": "boatwright",
  "sorcerer": "wizard",
  "mage": "wizard",
  "cleric": "priest",
  "magic-user": "wizard",
  "healer-mage": "magical-healer",
  "potion-maker": "alchemist"
};
const catalogDomains={
  "legacy": [
    "bread",
    "flour",
    "grain",
    "seed",
    "water",
    "water-source",
    "fuel",
    "wood",
    "trees",
    "axe",
    "sharpening",
    "abrasive",
    "iron",
    "ore",
    "mineral-deposit",
    "mining-tools",
    "furnace",
    "forge",
    "anvil",
    "bellows",
    "nails",
    "pegs",
    "stone",
    "clay",
    "mortar",
    "sand",
    "lime",
    "limestone",
    "housing",
    "timber",
    "saw",
    "fasteners",
    "roofing",
    "thatch",
    "container",
    "mill",
    "farm-tools",
    "land",
    "transport",
    "route",
    "leather",
    "hide",
    "tannins",
    "livestock",
    "fodder",
    "wool",
    "sheep",
    "shears",
    "yarn",
    "flax",
    "linen-yarn",
    "cloth",
    "linen",
    "loom",
    "clothing",
    "thread",
    "needle",
    "boots",
    "arrow",
    "shaft",
    "fletching",
    "feathers",
    "poultry",
    "arrowhead",
    "binding",
    "meat",
    "fish",
    "fishing-tools",
    "wages",
    "health",
    "food",
    "rest",
    "waste",
    "sanitation",
    "security",
    "equipment"
  ],
  "agriculture": [
    "orchard",
    "fruit",
    "vegetables",
    "root-crops",
    "legumes",
    "herbs",
    "spices",
    "vineyard",
    "grapes",
    "olives",
    "oilseed",
    "plant-oil",
    "press",
    "rice",
    "maize",
    "barley",
    "hay",
    "sickle",
    "plough",
    "draft-animal",
    "harness",
    "buckles",
    "irrigation",
    "ditch",
    "shovel",
    "manure",
    "compost",
    "organic-waste",
    "seed-store",
    "granary",
    "pest-control",
    "traps",
    "storage",
    "containers",
    "barrel",
    "hoops",
    "bees",
    "habitat",
    "honey",
    "wax",
    "hive",
    "straw",
    "mushrooms",
    "forage",
    "seasonal-access",
    "water-wheel",
    "windmill",
    "handmill",
    "grain-mill",
    "cattle",
    "goats",
    "pigs",
    "horse",
    "stable",
    "pack-animal",
    "eggs",
    "milk",
    "animal-fat",
    "bone",
    "horn",
    "fur",
    "game",
    "hunting-gear",
    "salt",
    "salt-source",
    "fishery",
    "shellfish",
    "seaweed"
  ],
  "food": [
    "cheese",
    "butter",
    "curds",
    "dried-meat",
    "smoked-fish",
    "pickles",
    "vinegar",
    "beer",
    "ale",
    "wine",
    "cider",
    "spirits",
    "fermented-drink",
    "still",
    "tea",
    "porridge",
    "stew",
    "pot",
    "rations",
    "travel-biscuit",
    "meal-service",
    "kitchen",
    "hearth",
    "oven",
    "pastry",
    "sweets",
    "market-food",
    "fish-market",
    "meat-market",
    "ice",
    "cold-source",
    "cold-store",
    "cooking-utensils",
    "tableware",
    "animal-slaughter",
    "knives",
    "food-preservation"
  ],
  "textiles": [
    "cotton",
    "hemp",
    "silk",
    "silkworms",
    "mulberry",
    "cotton-yarn",
    "hemp-fiber",
    "silk-yarn",
    "spindle",
    "spinning-wheel",
    "cordage",
    "rope",
    "canvas",
    "felt",
    "dye-plants",
    "dye",
    "mordant",
    "dyed-cloth",
    "bleached-cloth",
    "cotton-cloth",
    "silk-cloth",
    "padded-cloth",
    "cloak",
    "coat",
    "gloves",
    "hat",
    "belt",
    "bag",
    "sack",
    "blanket",
    "bedroll",
    "tent",
    "sailcloth",
    "sail",
    "net",
    "laundry",
    "soap",
    "alkali",
    "wood-ash",
    "buttons",
    "laces",
    "embroidery",
    "rug",
    "basket",
    "reeds",
    "mat",
    "parchment"
  ],
  "metallurgy": [
    "charcoal",
    "kiln",
    "coal",
    "copper-ore",
    "tin-ore",
    "lead-ore",
    "silver-ore",
    "gold-ore",
    "copper",
    "tin",
    "lead",
    "silver",
    "gold",
    "bronze",
    "zinc-ore",
    "zinc",
    "brass",
    "steel",
    "scrap-metal",
    "cast-metal",
    "mould",
    "metal-sheet",
    "wire",
    "drawplate",
    "hammer",
    "tongs",
    "file",
    "chisel",
    "drill",
    "rivet",
    "hinges",
    "chain",
    "lock",
    "key",
    "spring",
    "metal-pipe",
    "coin",
    "die",
    "gemstone",
    "cut-gem",
    "jewelry",
    "rare-metal",
    "light-metal",
    "hardened-alloy",
    "alchemical-silver",
    "precious-metal"
  ],
  "buildings": [
    "brick",
    "tile",
    "cut-stone",
    "gravel",
    "plaster",
    "glass-sand",
    "glass",
    "window",
    "door",
    "floor",
    "foundation",
    "wall",
    "roof-tile",
    "wood-shingle",
    "insulation",
    "mud-brick",
    "wattle",
    "daub",
    "wattle-wall",
    "stone-house",
    "timber-house",
    "bridge",
    "road",
    "well",
    "bucket",
    "cistern",
    "aqueduct",
    "drain",
    "sewer",
    "latrine",
    "public-bath",
    "fence",
    "gate",
    "watchtower",
    "fortification",
    "dock",
    "wharf",
    "warehouse",
    "workshop",
    "workbench",
    "market",
    "stalls",
    "inn",
    "bed",
    "chair",
    "table",
    "chest",
    "shelf",
    "lighting",
    "candle",
    "wicks",
    "lamp",
    "lantern",
    "torch",
    "firewood",
    "firebreak",
    "fire-response"
  ],
  "travel": [
    "cart",
    "wagon",
    "wheel",
    "axle",
    "saddle",
    "saddlebags",
    "reins",
    "horseshoe",
    "horse-care",
    "stirrup",
    "pack-saddle",
    "caravan",
    "carriage",
    "seat",
    "toll",
    "waystation",
    "guide-service",
    "messenger-service",
    "boat",
    "boats",
    "caulking",
    "fiber-packing",
    "resin",
    "oar",
    "raft",
    "sailing-ship",
    "rigging",
    "blocks",
    "anchor",
    "shipyard",
    "harbor-service",
    "navigation",
    "compass",
    "magnetic-stone",
    "maps",
    "survey",
    "measuring-tools",
    "ferry-service",
    "freight-service",
    "warehouse-service",
    "lighthouse",
    "tower"
  ],
  "equipment": [
    "bow",
    "bowstring",
    "crossbow",
    "mechanism",
    "bolt",
    "quiver",
    "spear",
    "staff",
    "club",
    "sling",
    "sling-stone",
    "sword",
    "dagger",
    "scabbard",
    "shield",
    "leather-armor",
    "padded-armor",
    "mail-armor",
    "plate-armor",
    "helmet",
    "masterwork-weapon",
    "masterwork-armor",
    "precision-tools",
    "backpack",
    "waterskin",
    "flask",
    "vial",
    "climbing-gear",
    "grappling-hook",
    "ladder",
    "crowbar",
    "pick",
    "sledge",
    "piton",
    "manacles",
    "lock-tools",
    "mirror",
    "magnifier",
    "spyglass",
    "hourglass",
    "bell",
    "whistle",
    "signal-flag",
    "chalk",
    "tinder",
    "dry-fiber",
    "fire-kit",
    "flint",
    "whetstone",
    "sewing-kit",
    "repair-kit",
    "artisan-tools",
    "cooking-kit",
    "fishing-kit",
    "disguise-kit",
    "writing-kit",
    "gaming-set",
    "musical-instrument"
  ],
  "medicine": [
    "medicinal-herbs",
    "apothecary-stock",
    "scale",
    "bandages",
    "salve",
    "splint",
    "medicine",
    "healer-kit",
    "medical-care",
    "midwifery",
    "hospital",
    "quarantine",
    "burial",
    "graveyard",
    "mortuary",
    "clean-water",
    "filter",
    "waste-collection",
    "refuse-site",
    "drainage-service",
    "grooming",
    "dentistry",
    "medical-record"
  ],
  "commerce": [
    "paper",
    "plant-fiber",
    "ink",
    "pigment",
    "quill",
    "book",
    "ledger",
    "seal",
    "contract",
    "weights-measures",
    "money-changing",
    "credit-service",
    "tax-collection",
    "customs",
    "guild",
    "apprenticeship",
    "merchant-house",
    "market-service",
    "auction",
    "pawn-service",
    "trade-goods",
    "legal-service",
    "court",
    "jail",
    "authority",
    "public-record",
    "education",
    "library",
    "school",
    "printing",
    "news-service",
    "translation",
    "scribe-service",
    "religious-service",
    "shrine",
    "offerings",
    "temple",
    "charity",
    "orphan-care",
    "elder-care",
    "household-service",
    "entertainment",
    "venue",
    "bath-service",
    "repair-service",
    "guard-service",
    "military-supply",
    "garrison",
    "courier-network",
    "undertaking"
  ],
  "fantasy": [
    "arcane-training",
    "spell-research",
    "arcane-workspace",
    "spell-service",
    "divine-service",
    "druidic-service",
    "spell-components",
    "component-stock",
    "animal-reagents",
    "arcane-focus",
    "ritual-space",
    "ritual-service",
    "alchemy-workshop",
    "alchemical-stock",
    "alchemical-remedy",
    "magical-ink",
    "enchantment-service",
    "magic-scroll",
    "magic-potion",
    "magic-wand",
    "magic-staff",
    "magic-ring",
    "magic-weapon",
    "magic-armor",
    "enchanted-garment",
    "enchanted-light",
    "enchanted-tool",
    "magic-item-repair",
    "magical-healing",
    "magical-water",
    "magical-food",
    "magical-transport",
    "magical-message",
    "magical-ward",
    "magical-identification",
    "magical-cooling",
    "magical-sanitation",
    "magical-construction",
    "magical-agriculture",
    "magical-workshop",
    "construct-labor",
    "construct-maintenance",
    "familiar-care",
    "monster-harvest",
    "monster-reagent",
    "magical-beast-transport",
    "animal-care",
    "arcane-academy",
    "temple-infirmary",
    "planar-trade",
    "adventuring-service",
    "dungeon-salvage",
    "relic-restoration",
    "exotic-hide",
    "exotic-leather",
    "rare-wood",
    "rare-crystal",
    "ritual-permit",
    "magic-regulation",
    "magical-security",
    "airship",
    "magical-lift",
    "airship-port"
  ]
};
const core=(function engine(C,O,V,A,D){
 "use strict";
 const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
 const obj=x=>x&&typeof x==="object"&&!Array.isArray(x)?x:{};
 const str=(x,n=240)=>typeof x==="string"?x.trim().slice(0,n):"";
 const arr=(x,n=64)=>Array.isArray(x)?x.slice(0,n):[];
 const keys=x=>arr(x).map(v=>str(v,80)).filter(Boolean);
 const num=(v,d,min,max)=>Number.isInteger(v)?Math.max(min,Math.min(max,v)):d;
 const uniq=x=>[...new Set(x)];
 const validId=x=>typeof x==="string"&&/^[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,79}$/.test(x)&&!["__proto__","constructor","prototype"].includes(x);
 const ids=x=>uniq(keys(x).filter(validId));
 function ctx(input){
   const c=obj(input.context), s=obj(c.settlement), p=obj(c.person), o=obj(c.observer);
   return {c,s,p,o,recipes:obj(c.recipes),variants:obj(c.productionVariants),sources:obj(c.sources),shortages:ids(c.shortages)};
 }
 function recipe(id,c){
   if(own(c.recipes,id)){const r=obj(c.recipes[id]);return {role:str(r.role)||"unspecified provider",needs:ids(r.needs),label:str(r.label)||id,origin:"context-recipe"};}
   if(own(C,id)){const [role,needs,label]=C[id], options=own(V,id)?Object.keys(V[id]):[]; const requested=own(c.variants,id)?str(c.variants[id],80):""; if(requested){if(!own(V,id)||!own(V[id],requested))throw Error("Unknown production variant "+id+":"+requested);const [vr,vn]=V[id][requested];return {role:vr,needs:vn,label,origin:"selected-variant-hypothesis",variant:requested,options};}return {role,needs,label,origin:"default-hypothesis",options};}
   return {role:"unknown",needs:[],label:id,origin:"unknown"};
 }
 function source(id,c){
   const s=own(c.sources,id)?obj(c.sources[id]):{};
   const status=["local","imported","household","unavailable","unknown"].includes(s.status)?s.status:"unknown";
   return {status, ...(str(s.provider)?{provider:str(s.provider)}:{}),...(str(s.location)?{location:str(s.location)}:{}),...(str(s.ref)?{ref:str(s.ref)}:{})};
 }
 function dependency(input={}){
   input=obj(input);const c=ctx(input), roots=ids(input.roots);
   const maxDepth=num(input.maxDepth,2,0,8), maxNodes=num(input.maxNodes,18,1,100);
   const q=roots.map(id=>({id,depth:0})), seen=new Set(), nodes=[], edges=[], frontier=[];
   while(q.length){
     const {id,depth}=q.shift();if(seen.has(id))continue;
     if(nodes.length>=maxNodes){frontier.push(id);continue;}
     seen.add(id);const r=recipe(id,c), s=source(id,c);
     const unavailable=c.shortages.includes(id)||s.status==="unavailable";
     nodes.push({id,role:r.role,label:r.label,origin:r.origin,...(r.variant?{variant:r.variant}:{}),...(r.options?.length?{variants:r.options}:{}),source:s,unavailable});
     // A supplied import is a boundary unless external tracing was requested.
     if(s.status==="imported"&&!input.traceImports)continue;
     for(const need of r.needs){
       edges.push([id,need]);
       if(depth<maxDepth)q.push({id:need,depth:depth+1});else if(!seen.has(need))frontier.push(need);
     }
   }
   const pending=uniq(frontier.filter(id=>!seen.has(id)));
   return {version:"1.0.0",roots,nodes,edges,frontier:pending,truncated:pending.length>0,
     scope:"Dependency hypotheses, not proof of local providers or production capacity. Cycles are shared maintenance dependencies, not infinite requirements."};
 }
 function facts(input){
   const c=ctx(input), observer=c.o, audience=input.audience==="narrator"?"narrator":"resident", personId=str(c.p.id,80), observerId=str(observer.id,80)||personId;
   return arr(c.c.facts,100).map(f=>obj(f)).filter(f=>validId(f.id)&&str(f.text,500)).filter(f=>{
     if(audience==="narrator")return true;
     return f.visibility==="public"||f.visibility==="observed"&&arr(f.observedBy).includes(observerId)||f.visibility==="known"&&arr(f.knownBy).includes(observerId);
   }).map(f=>({id:f.id,text:str(f.text,500),status:["canon","observed","inferred","proposed","rumor"].includes(f.status)?f.status:"unspecified",tags:keys(f.tags),salience:num(f.salience,1,0,4),...(str(f.ref)?{ref:str(f.ref)}:{})}));
 }
 function compactText(lines,max){
   let text="", omitted=0;
   for(const line of lines){const s=(text?" ":"")+line;if(text.length+s.length<=max)text+=s;else omitted++;}
   return {text,omitted};
 }
 function describe(input={}){
   input=obj(input);const c=ctx(input), level=num(input.level,1,0,4), maxChars=num(input.maxChars,400,0,8000), focus=keys(input.focus), all=facts(input);
   const ranked=all.map((f,i)=>({f,i,score:f.salience+5*f.tags.filter(t=>focus.includes(t)).length+8*(focus.includes(f.id)?1:0)})).sort((a,b)=>b.score-a.score||a.i-b.i);
   const selected=ranked.filter(({f})=>focus.includes(f.id)||f.tags.some(t=>focus.includes(t))||f.salience>=Math.max(0,3-level)).slice(0,[1,3,6,12,24][level]).map(x=>x.f);
   const subject=str(input.subject)||str(c.p.name)||str(c.s.name)||"Subject";
   const shown=compactText([subject+".",...selected.map(f=>f.status==="canon"||f.status==="observed"?f.text:"["+f.status+"] "+f.text)],maxChars);
   const visibleIds=new Set(selected.map(f=>f.id));
   return {version:"1.0.0",subject,level,...shown,facts:selected,hooks:ranked.filter(x=>!visibleIds.has(x.f.id)).slice(0,24).map(x=>({id:x.f.id,tags:x.f.tags})),unspecified:selected.length===0, budget:{unit:"UTF-16 code units, not model tokens",maxChars}};
 }
 function expand(input={}){
   input=obj(input);
   if(input.kind==="dependency")return dependency({...input,roots:ids(input.roots||[input.hook])});
   if(input.kind==="fact"&&validId(input.hook))return describe({...input,focus:uniq([input.hook,...keys(input.focus)]),level:num(input.level,2,0,4)});
   throw Error("expand requires kind=dependency or kind=fact with a stable hook");
 }
 function dayInLife(input={}){
   input=obj(input);const c=ctx(input), p=c.p,s=c.s,role=str(p.occupation,80).toLowerCase().replace(/\s+/g,"-")||"resident";
   const resolvedRole=own(A,role)?A[role]:role;
   const r=own(O,resolvedRole)?O[resolvedRole]:O.resident;
   const roots=uniq(["food","water","housing","clothing","health","waste","wages",...r.tools,...ids(p.needs)]);
   const level=num(input.level,1,0,4),maxChars=num(input.maxChars,800,0,8000);
   const label=str(p.name)||"Resident", settlement=str(s.name)||"unspecified settlement", type=["homestead","hamlet","village","town","city"].includes(s.type)?s.type:"unspecified";
   const profile={name:label,occupation:role,occupationProfile:own(O,resolvedRole)?resolvedRole:"resident",settlement,type,season:str(s.season)||"unknown",weather:str(s.weather)||"unknown",wealth:str(p.wealth)||"unknown",technology:str(s.technology)||"unknown"};
   // No invented family, wage, schedule hours, specific shops, or private belief.
   const schedule=[["start","Obtain food and water; prepare for obligations."],["work",r.work+"."],["upkeep","Maintain clothing, shelter and working equipment."],["relationships","Attend to known household or social obligations, if any."],["end","Arrange rest and preparation for the next day."]];
   const guards={grub:["food","water"],upkeep:uniq(["health","clothing",...r.tools]),accommodation:["housing"],relationships:r.contacts,downtime:["rest"],shifts:["wages",...(resolvedRole==="guard"?["relief and supervision"]:[])]};
   const geographical=type==="homestead"||type==="hamlet"?"Specialist services may be shared, itinerant, imported or performed by the household.":type==="village"?"Some specialists may be local; verify which services require travel.":type==="town"||type==="city"?"Several occupational roles may be distinct; verify supply districts and upstream imports.":"Provider geography is not established.";
   const d=dependency({...input,roots,maxDepth:num(input.maxDepth,1,0,8),maxNodes:num(input.maxNodes,20,1,100)});
   const pressures=[r.strain,geographical,...(profile.weather==="unknown"?[]:["Assess travel, work exposure and shelter against supplied weather: "+profile.weather+"."]),...d.nodes.filter(n=>n.unavailable).map(n=>"Possible interruption: "+n.id+".")];
   const visible=describe({...input,subject:label,level,maxChars:Math.floor(maxChars/3)});
   const output=compactText(["Proposed routine for "+label+", "+role+".",...schedule.slice(0,level===0?2:5).map(x=>x[1]),...(level>=2?pressures:[]),...(visible.facts.length? [visible.text]:[])],maxChars);
   return {version:"1.0.0",status:"proposed-routine",profile,...output,schedule,guards,contacts:r.contacts,pressures,knownFacts:visible.facts,dependencyRoots:roots,dependencies:d,hooks:[...r.tools.map(id=>({kind:"dependency",id})),...visible.hooks.map(h=>({kind:"fact",...h}))],perspective:"Narrator planning output; not an assertion of the resident's private beliefs or testimony."};
 }
 function consequences(input={}){
   input=obj(input);const c=ctx(input), failed=ids(input.failed), roots=ids(input.roots);
   const d=dependency({...input,roots,maxDepth:num(input.maxDepth,5,0,8),maxNodes:num(input.maxNodes,64,1,100)});
   const affected=new Set(failed);for(const n of d.nodes)if(n.unavailable)affected.add(n.id);
   const initial=new Set(affected), links=[];
   let changed=true;while(changed){changed=false;for(const [consumer,need] of d.edges){if(affected.has(need)&&!affected.has(consumer)){affected.add(consumer);links.push([need,consumer]);changed=true;}}}
   return {version:"1.0.0",failed:[...initial],potentiallyAffected:roots.filter(x=>affected.has(x)),propagated:[...affected].filter(x=>!initial.has(x)),links,frontier:d.frontier,completeWithinGraph:!d.truncated,qualification:"Conditional exposure only. Inventories, substitutes, existing equipment, imports, reserves and recovery time determine actual impact; no automatic economic or canon changes."};
 }
 function selfTest(){
   function check(ok,label){if(!ok)throw Error(label);return label;}
   const passed=[];
   const a=dependency({roots:["axe"],maxDepth:8,maxNodes:100});
   passed.push(check(a.nodes.some(n=>n.id==="ore")&&a.nodes.some(n=>n.id==="sharpening"),"axe traces ore and maintenance"));
   passed.push(check(new Set(a.nodes.map(n=>n.id)).size===a.nodes.length,"cycles deduplicated"));
   const b=dependency({roots:["arrow"],maxNodes:1});
   passed.push(check(b.nodes.length===1&&b.frontier.includes("fletching"),"bounded frontier"));
   const c=dependency({roots:["axe"],context:{sources:{axe:{status:"imported"}}}});
   passed.push(check(c.nodes.length===1,"import boundary"));
   const x=describe({subject:"Door",maxChars:120,level:4,context:{facts:[{id:"hinge",text:"Iron hinge.",visibility:"public",status:"canon"},{id:"secret",text:"Hidden key.",visibility:"narrator",status:"canon"}]}});
   passed.push(check(x.text.includes("Iron hinge")&&!JSON.stringify(x).includes("Hidden key"),"audience filter"));
   passed.push(check(x.text.length<=120,"character limit"));
   const d=dayInLife({context:{person:{occupation:"fletcher"},settlement:{type:"hamlet"}}});
   passed.push(check(d.status==="proposed-routine"&&d.dependencyRoots.includes("fletching")&&d.pressures.some(t=>t.includes("itinerant")),"resident context and fletcher"));
   const e=consequences({roots:["arrow"],failed:["feathers"],maxDepth:8,maxNodes:100});
   passed.push(check(e.potentiallyAffected.includes("arrow"),"reverse exposure"));
   const f=dependency({roots:["fasteners"],context:{recipes:{fasteners:{role:"carpenter",needs:["pegs"]}}},maxDepth:2});
   passed.push(check(f.nodes.some(n=>n.id==="pegs")&&!f.nodes.some(n=>n.id==="nails"),"context overrides defaults"));
   passed.push(check(JSON.stringify(a)===JSON.stringify(dependency({roots:["axe"],maxDepth:8,maxNodes:100})),"deterministic"));
   for(const [id,r] of Object.entries(C))for(const d of r[1])check(own(C,d),"unknown dependency "+id+":"+d);
   for(const [id,r] of Object.entries(O))for(const d of r.tools)check(own(C,d),"unknown occupation dependency "+id+":"+d);
   for(const [id,vs] of Object.entries(V))for(const [v,r] of Object.entries(vs))for(const d of r[1])check(own(C,d),"unknown variant dependency "+id+":"+v+":"+d);
   passed.push("catalog references resolve");
   const m=dependency({roots:["magic-potion"],maxDepth:3,maxNodes:60});passed.push(check(m.nodes.some(n=>n.id==="alchemy-workshop")&&m.nodes.some(n=>n.id==="spell-service"),"magic item and mundane support"));
   const v=dependency({roots:["arrowhead"],context:{productionVariants:{arrowhead:"stone"}},maxDepth:2});passed.push(check(v.nodes.some(n=>n.id==="flint")&&!v.nodes.some(n=>n.id==="iron"),"explicit alternative materials"));
   const y=dependency({roots:["water"],context:{productionVariants:{water:"magical"},recipes:{water:{role:"custom",needs:["well"]}}}});passed.push(check(y.nodes.some(n=>n.id==="well")&&!y.nodes.some(n=>n.id==="magical-water"),"canon override precedes variant"));
   const w=dayInLife({context:{person:{occupation:"blacksmith"}}});passed.push(check(w.profile.occupationProfile==="smith"&&w.dependencyRoots.includes("forge"),"occupation aliases"));
   const z=dependency({roots:["housing"],context:{productionVariants:{housing:"mud-brick"}},maxDepth:3});passed.push(check(z.nodes.some(n=>n.id==="mud-brick"),"regional construction variant"));
   const normal=dependency({roots:["water"],maxDepth:1});passed.push(check(!normal.nodes.some(n=>n.id==="magical-water"),"no implicit magical supply"));
   let reject=false;try{dependency({roots:["water"],context:{productionVariants:{water:"unknown-option"}}});}catch(e){reject=true;}passed.push(check(reject,"invalid variant rejected"));
   return {passed:passed.length,checks:passed};
 }
 return Object.freeze({describe,expand,dayInLife,dependencies:dependency,consequences,selfTest});
})(catalog,occupations,productionVariants,occupationAliases,catalogDomains);
const api=(function wrap(core){
 const ops=["describe","expand","dayInLife","dependencies","consequences"];
 function run(name,i){
   i=i&&typeof i==="object"?i:{};
   const r=core[name](i);
   if(name==="dayInLife"&&i.interview===true){
     const job=r.profile.occupation,work=r.schedule.find(x=>x[0]==="work")[1];
     r.testimony="Proposed resident voice: I begin by seeing to food and water. My work is to "+work+" I maintain my equipment and try to leave time to rest.";
     r.nationalGuards={geography:[r.profile.type,r.profile.weather],utility:[job,...r.dependencyRoots],authority:["Verify who controls pay, access, land and trade."],resources:r.dependencyRoots,danger:r.pressures,society:r.contacts};
   }
   if(i.format!=="compact")return r;
   const g=r.dependencies||(r.nodes&&r.edges?r:null),o={v:r.version,op:name};
   if(r.status)o.status=r.status;if(r.text)o.text=r.text;if(r.testimony)o.testimony=r.testimony;
   if(r.facts||r.knownFacts)o.facts=(r.facts||r.knownFacts).map(x=>[x.id,x.status,x.text]);
   if(r.hooks)o.hooks=r.hooks.map(h=>[h.kind||"fact",h.id]);
   if(g){o.roots=g.roots;o.nodes=g.nodes.map(n=>[n.id,n.role,n.source.status,n.unavailable?1:0,...(n.variant?[n.variant]:[])]);o.edges=g.edges;o.frontier=g.frontier;}
   if(r.potentiallyAffected)o.affected=r.potentiallyAffected;if(r.propagated)o.propagated=r.propagated;
   if(r.pressures)o.pressures=r.pressures;if(r.nationalGuards)o.nationalGuards=r.nationalGuards;
   const budget=Number.isInteger(i.maxResponseChars)?Math.min(20000,Math.max(160,i.maxResponseChars)):1800;
   if(JSON.stringify(o).length<=budget)return o;
   const omitted=[];
   for(const k of ["pressures","nationalGuards","text","testimony","facts","edges","nodes","propagated","affected","hooks","frontier","roots"]){
     if(!Object.prototype.hasOwnProperty.call(o,k))continue;
     delete o[k];omitted.push(k);o.omitted=omitted;o.retry="Narrow roots/focus or increase maxResponseChars.";
     if(JSON.stringify(o).length<=budget)return o;
   }
   return {v:r.version,op:name,status:"budget-too-small",retry:"Narrow request."};
 }
 const a=Object.fromEntries(ops.map(name=>[name,i=>run(name,i)]));
 a.selfTest=()=>{const r=core.selfTest();const x=a.dependencies({roots:["arrow"],format:"compact",maxResponseChars:240,maxDepth:8});if(JSON.stringify(x).length>240)throw Error("compact budget");r.checks.push("serialized compact budget");const y=a.dayInLife({interview:true,context:{person:{occupation:"fletcher"}}});if(!y.testimony.startsWith("Proposed resident voice:")||!y.nationalGuards.geography)throw Error("interview framing");r.checks.push("resident interview and national GUARDS");return {passed:r.checks.length,checks:r.checks};};
 return Object.freeze(a);
})(core);
root.generator=root.generator||{};
root.generator.world_detail=api;
if(typeof module==='object'&&module.exports)module.exports=api;
})(typeof globalThis!=='undefined'?globalThis:this);
