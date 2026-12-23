"""Title screening for the curated feed. Empty means keep."""
import re, html, unicodedata

def norm(text):
    return re.sub(r'[\W_]+',' ',unicodedata.normalize('NFKC',html.unescape(text)).lower()).strip()

def _adjacent_topic(t):
    """Exclude the seven peripheral topics from the third review by task."""
    def has(pattern):
        return re.search(r'\b(?:' + pattern + r')', t) is not None

    # Keep crossovers with explicit generation, dispatch or trading decisions.
    if has(r'unit commitment|market clearing|bidding|bid strategy|offering strateg|'
           r'electricity market|power market|spot market|ancillary service market|'
           r'energy market|regulation market|market participation|energy trading|'
           r'electricity trading|electricity price|power price|contract settlement|'
           r'demand response|reserve dispatch|economic dispatch|power system dispatch|'
           r'load forecast|demand forecast|renewable power forecast|scenario generation|'
           r'wind power forecast|solar power forecast|(?:pv|photovoltaic) (?:power |generation )?forecast|'
           r'stream ?flow|reservoir (?:inflow|operation|optimization|scheduling)|'
           r'hydropower|hydro wind|wind solar|hydro solar|hydro pv|virtual power plant|'
           r'microgrid (?:re)?scheduling|coordinated dispatch|joint dispatch|storage dispatch|'
           r'electricity arbitrage|market based|electricity carbon'):
        return ''
    if has(r'traction power supply|railway power conditioner'):
        return '车辆充电与交通网络'
    if has(r'optimal power flow|ac ?opf\b|dc ?opf\b'):
        if has(r'chance constrain|stochastic|distributionally robust|uncertainty|'
               r'probabilistic|marginal (?:price|emission)|dispatch|renewable curtailment'):
            return ''
        if has(r'bound tightening|interior point|hardware in the loop|multiple (?:local |ac |acopf |opf )*'
               r'solutions|distributed ac|scalable solution|numerical (?:algorithm|method)|'
               r'convergence|solver|newton raphson|computational acceleration'):
            return '最优潮流数值算法'
    if has(r'urban (?:stormwater|storm water|flood|inundation|drainage|pluvial)|'
           r'compound flood.*(?:depth|inundation|points of interest)|storm sewer|urban waterlogging'):
        return '城市雨洪与局地淹没风险'
    if has(r'(?:power|distribution system|distribution network|service|load) restoration|'
           r'restoration of (?:interconnected |integrated |active )?(?:distribution|electricity gas)|'
           r'dynamic line rating|state of charge balancing|soc balancing|uninterruptible power|'
           r'power control.*(?:dfig|wind turbine)|(?:pv|photovoltaic) supercapacitor.*stability|'
           r'stability.*(?:pv|photovoltaic) supercapacitor|'
           r'(?:predictive control|control algorithm|controller).*frequency regulation|'
           r'frequency regulation.*(?:predictive control|control algorithm|controller)'):
        return '电网故障恢复与设备控制'
    if has(r'en route (?:ev |electric vehicle )?charging|'
           r'pre paid (?:smart )?charging|(?:fast charging|charging) station (?:location|siting)|'
           r'(?:location|planning|siting).*(?:fast |vehicle |ev )charging stations?|'
           r'(?:power traffic|transportation) network.*(?:routing|behavioral preferences|user equilibrium)|'
           r'(?:vehicle to grid|grid to vehicle|v2g\b).*review'):
        return '车辆充电与交通网络'
    if has(r'co scheduling|integrated energy system.*schedul|power hydrogen.*schedul|'
           r'electricity hydrogen.*schedul|storage (?:optimization|sizing|planning)|'
           r'(?:planning|sizing|optimization) of (?:hybrid )?energy storage'):
        return ''
    if has(r'(?:heterogeneous|alkaline|pem) electroly[sz]ers?|'
           r'(?:electrolysis|electroly[sz]er).*waste heat|'
           r'wind to hydrogen.*(?:review|component|pathway)|'
           r'(?:soec|solid oxide electrolysis).*off grid.*hydrogen|'
           r'liquid air energy storage.*fuel cell|green methanol|waste tire|'
           r'hydrogen production.*(?:reactor|catalyst|electrochemistry)'):
        return '制氢与工业工艺'
    if has(r'electric heating.*(?:solar|photovoltaic)|incident irradiance.*(?:bifacial|arrays)|'
           r'(?:pvt|photovoltaic thermal) collector|space based solar|wave energy system|'
           r'coal fired.*(?:steam extraction|extraction steam)'):
        return '光热设备与其他发电技术'
    if has(r'msmes?\b|sector integrated models.*decarboni[sz]|'
           r'quantum computing.*energy system planning|climate energy risks|'
           r'(?:wind|photovoltaic|pv|solar) (?:power |energy |power generation |generation )?potential\b'):
        return '长期资源潜力与宏观能源转型'
    return ''



def screen(title):
    t=norm(title)
    def has(pattern):
        return re.search(r'\b(?:'+pattern+r')',t) is not None
    # Journal notices and homonyms that can bypass broad keyword matches.
    if re.match(r'^(?:\d{4} )?(?:index ieee|corrigendum|erratum|retraction|correction to|author correction)\b',t):
        return '期刊索引与勘误'
    if has(
            r'sandstone reservoir|oil reservoir|petroleum reservoir|pore network|salt precipitation|'
            r'reuse cent|computing power dispatch.*(?:corporate|esg)|corporate cost of debt'):
        return '非水库或电力调度研究'

    adjacent = _adjacent_topic(t)
    if adjacent:
        return adjacent

    # Market participation, operational decisions and forecast targets take
    # precedence over equipment and other domain words in the same title.
    if has(
            r'unit commitment|stochastic uc\b|security constrained uc|bidding|market clearing|'
            r'electricity market|power market|ancillary service market|spot market|energy trading|'
            r'electricity trading|demand response|bilateral contract|power purchase agreement|'
            r'electricity price forecast|electricity price prediction|day ahead market|capacity market|'
            r'virtual power plant|frequency regulation market|joint energy and regulation market'):
        return ''
    if has(
            r'economic dispatch|optimal dispatch|reserve dispatch|power dispatch|power system dispatch|'
            r'dispatchable region|load forecast|load prediction|demand forecast|scenario generation|'
            r'scenario reduction|reservoir (?:operation|scheduling|optimization)|cascade reservoir|'
            r'water allocation|hydropower (?:generation|scheduling|operation)|wind solar|'
            r'solar wind (?:power|energy|hydro)|hydro wind|hydro solar|hydro pv|wind hydro|power ramp'):
        return ''
    if has(
            r'wind|photovoltaic|solar|pv\b|irradiance|renewable|stream ?flow|run ?off|river flow|inflow|'
            r'flood|water level|rainfall|precipitation|hydrolog|hydropower|river discharge|electricity|'
            r'net load') and has(
            r'forecast|nowcast|prediction interval|probabilistic prediction|predicting (?:wind|solar|'
            r'photovoltaic|stream|runoff|flood)|(?:power|speed|irradiance|runoff|streamflow|generation|'
            r'output|inflow|flood|discharge|water level) prediction'):
        return ''
    if has(
            r'power system|power grid|wind|solar|pv\b|photovoltaic|renewable|hydro|microgrid|'
            r'energy storage|bess\b|distribution network|energy system|battery|batteries|electricity|'
            r'integrated energy') and has(
            r'sizing|capacity configuration|storage planning|storage optimization|storage configuration|'
            r'storage dispatch|dispatch\b|reschedul|optimal operation|coordinated operation|'
            r'economic operation|scheduling|market participation|energy arbitrage|electricity arbitrage|'
            r'peak shaving'):
        if not has(
            r'packet scheduling|response scheduling.*secondary control|computing power dispatch|'
            r'hybrid trucks|chemical production scheduling|ethylene glycol'):
            return ''

    if has(
            r'planning of grid forming bess|bess planning|planning of energy storage|'
            r'energy storage planning|optimal sizing of (?:battery|storage)'):
        return ''
    if has(r'maximum power point tracking|stability analysis.*synchronous condenser'):
        return '设备控制与稳定性'

    # Adjacent topics with no explicit operational or market objective.
    if has(
            r'frequency (?:response|control|trajectory|quality|nadir|dynamic|support capability|sharing)|'
            r'emergency frequency|under frequency|load shedding|inertia (?:limit|estimation|pinning|'
            r'enhancement)|virtual inertia|generator tripping|peak to peak control|kinetic energy margin|'
            r'inertia control|voltage (?:support|regulation|control)|reactive power control|'
            r'unbalanced voltage|low voltage ride through|lvrt|interharmonic|decoupling control|'
            r'secondary control|yaw (?:predictive )?control|power control of wind turbine|'
            r'power regulation of wind turbine|short circuit|damping suppression|oscillation|resonance|'
            r'electromagnetic transient|emt emt|grid compliance|grid strength|power system strength|'
            r'admittance identification|eigenvalue|emtp|coherency identification|'
            r'dynamic component modeling|shunt reactor|load frequency control|time varying amplitude|'
            r'power router|energy router|reachability analysis for vsc|control.*(?:gfms|gfls)|'
            r'ternary pumped storage.*laboratory|high altitude wind energy|active pumping system|'
            r'emergency control|finite control set|actuator fault|control drums|embedded hvdc|'
            r'multi voltage level dc microgrid|active distribution networks with smart loads'):
        return '电网控制与稳定性'
    if has(r'frequency regulation') and not has(r'storage|economic|optimal operation|market|offer|reserve|coordinated dispatch'):
        return '调频控制'
    if has(
            r'state estimation|fault (?:prediction|propagation|detection|location|identification)|'
            r'high impedance fault|pilot protection|relay protection|cyber physical attacks|'
            r'observation attacks|catching attacks|attack detection|packet scheduling|'
            r'parameter identifiability|composite load modeling|physical simulation challenge|'
            r'power grid model generation|distribution network equivalent|'
            r'distribution network reconfiguration|topology transition|'
            r'distribution system[s]? with a three point interface|'
            r'reliability assessment of composite generation|risk of grid infrastructure|edge monitoring|'
            r'digital twin.*unbalanced distribution|electrified highways|embedded dc.*architecture'):
        return '电网计算与故障防护'
    if has(r'power flow') and not has(r'optimal power flow|opf\b|acopf|market|dispatch|planning|schedule|economic operation'):
        return '常规潮流计算'

    if has(
            r'soil (?:water|moisture|structural)|vadose zone|terrestrial water storage|land evaporation|'
            r'actual evapotranspiration|evapotranspiration partition|rainfall (?:erosivity|concentration)|'
            r'connectivity of .*rainfall|rainfall.*infiltration|extreme precipitation with warming|'
            r'light precipitation|river network communit|hypoxia|deoxygenation|stratification|'
            r'land subsidence|flood resilience|resilience to flash flood|flood.*road network|'
            r'urban flood simulation|wetland|desert restoration|nitrous oxide|watershed transport|'
            r'snow drought|moisture source|debris (?:flow|flood)|glacial lake outburst|lake cluster|'
            r'ice growth|experimental hillslope|fish mortality|geological hydrological|underground spaces'):
        return '水环境、地质与灾害影响'
    if has(r'wind farm layout|photovoltaic|solar|pv\b|pvt\b') and has(
            r'segmentation|shadow mapping|module[s]? (?:using|under|performance)|pv module|'
            r'photovoltaic module|power point tracking|hail prone|outlet temperature|spectral exergy|'
            r'specification sheet|optimizer deployment|building fa[cç]ade|solar dryer|optoelectrical|'
            r'crystalline silicon|photovoltaic system performance factors|greenhouse[s]?\b|inter module|'
            r'i v curve|wind farm layout|solar evaporator|solar water harvesting'):
        return '风光设备、材料与布局'
    if has(
            r'data center capacity.*water|foreign aid|water shortage|adoption in residential|'
            r'eminent domain|financial performance|energy security|labour reallocation|labor reallocation|'
            r'fuel substitution in manufacturing|balcony photovoltaic|financial development|covid 19|'
            r'solar energy scaling|decarbonisation pathways for a steel|'
            r'life cycle assessment of the.*plant|communities development.*school|entropy flow'):
        return '能源经济与社会影响'
    if has(
            r'monorail|redox active materials|ventilation cooling|flow separation|hydraulic interference|'
            r'battery emulator|alloys|solid state hydrogen storage|xylitol|'
            r'experimental investigation of .*?(?:compressed air|pumped thermal)|soil heat storage|'
            r'blade angle|pumped storage.*(?:water hammer|cavitation|runner|penstock)'):
        return '储能设备与单体试验'
    if has(
            r'fuel cell electric vehicle|electric buses|uavs?\b|hybrid mining truck|driving tasks|'
            r'hybrid trucks|eco driving|airport mobility|hybrid ship|vehicle integrated photovoltaic'):
        return '车辆与交通工具'
    if has(
            r'district heating|ammonia synthesis|ethylene glycol|3e benefits|natural gas transmission|'
            r'carbon accounting.*thermal power|water management.*pemfc|associated gas|'
            r'green ammonia production|waste gasification|combustor|solid waste|hydrogen refueling|'
            r'desalinated water|flow field.*fuel cells?|membrane properties|eco exergy'):
        return '工业工艺与供热'

    # Keep the first review's broader fallback for titles not classified above.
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
