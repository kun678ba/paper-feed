"""Title exclusions from the reviewed 650-item preview. Empty means keep."""
import re, html, unicodedata

def norm(text):
    return re.sub(r'[\W_]+',' ',unicodedata.normalize('NFKC',html.unescape(text)).lower()).strip()

def screen(title):
    t=norm(title)
    def has(pattern):
        return re.search(r'\b(?:'+pattern+r')',t) is not None
    # Focus takes precedence over the exclusions.
    if has(r'electricity market|power market|spot market|market clearing|ancillary service|electricity pric|power pric|electricity trad|energy trad|bidding|day ahead|intraday|intra day|demand response|microgrid schedul|planning of grid forming bess|unit commitment|economic dispatch|optimal dispatch|dispatch(?:ing)?\b|reschedul|storage sizing|sizing of energy storage|energy storage configuration|energy storage planning|bess planning|storage capacity|frequency regulation|(?:power|grid|microgrid|distribution network|energy system|transmission expansion) planning|renewable integration|wind solar|hydro wind|hydro solar|hydro pv|wind hydro|pumped stor|pumped hydro|water allocation|reservoir operat|reservoir schedul|reservoir optim|hydropower generat|hydropower schedul|cascade reservoir|virtual power plant|interprovincial|scenario generation|power purchase|bilateral contract|load forecast|demand forecast|curtailment|power ramp'):
        return ''
    if has(r'wind|solar|photovoltaic|pv\b|irradiance|renewable|runoff|run off|river flow|river discharge|stream ?flow|rainfall|precipitation|inflow|reservoir|hydropower|electricity|net load|microgrid|energy storage|bess\b|distribution network|flood|water level') and has(r'forecast|nowcast|scenario|schedul|dispatch|trading|market|complementar|coordinated operation|operational optim|optimal operation|prediction interval|probabilistic prediction|uncertainty quantification|predicting (wind|solar|photovoltaic|stream|runoff|flood)|(?:power|speed|irradiance|runoff|streamflow|generation|output) prediction'):
        return ''
    if has(r'groundwater|ground water|aquifer|hydrogeolog|karst|geochem|sediment|contamina|pollut|remediat|water quality|water blackening|microplastic|nitrate|nitrogen|denitrif|sorption|phosphorus|microb|salinity|chloride|dissolved organic|isotop|biodiversity|habitat|erosion|sulfur cycling|water chemistry|greenhouse gas emission|permafrost|riparian|soil organic|soil erosion|ecotoxic|solute transport|algal|eutroph|turbidity|waterborne|fish migration'):
        return '水质、地下水与生态'
    if has(r'photovoltaic|solar|pv\b|wind|turbine|blade|inflow turbine|rotor') and has(r'recycling|recyclability|degradation|soiling|coating|structural health|thermal performance|thermal management|encapsul|optical|perovskite|solar cell|pv cell|cooling|crack|defect|module failure|fault diagnos|fault detect|blade|fatigue|pitch control|torque control|wake|aerodynamic|aeroelastic|mooring|drivetrain|gearbox|vibration|hydrodynamic|rotor|delamination|turbulence|noise barrier|dust deposition|collector|solar still|floating offshore wind turbine|solar desalination|torsional'):
        return '风机机械与光伏器件'
    if has(r'small signal|large signal|oscillat|converter|inverter|droop control|voltage stabil|voltage control|voltage regulation|short circuit|transient stabil|transient simulation|negative damping|phase locked|power electronic|grid forming|grid following|overcurrent|impedance|fault current|fault location|fault detection|fault isolation|fault diagnos|fault ride|fault identification|transformer winding|relay protection|differential protection|distance protection|harmonic|synchronization|damping control|phasor measurement|cyber attack|false data injection|power quality|surge arrester|frequency estimation|voltage sag|voltage source|subsynchro|power system stabilizer|electromagnetic transient|resonance suppression|electromechanical|line protection|travelling wave|traveling wave|switching transient|islanding detection|signal stabil|short term voltage|motor drive'):
        return '电力电子、故障与稳定控制'
    if has(r'underground gas storage|energy harvest|air conditioning|heat exchanger|combustion|thermodynamic|waste heat|thermal conductivity|adsorption|thermal runaway|cooling system|building envelope|hydrogen embrittlement|heat transfer|pyrolysis|cataly|porous media|turbomachin|fuel cell membrane|thermal comfort|liquid organic hydrogen|re compression cycle|material synthesis|energy poverty|firm level|corporate social|household poverty|heating price|carbon price forecast|emission permit|heating demand|green bond|esg\b|renewable energy stock|crude oil'):
        return '热工、材料和泛能源经济'
    return ''
