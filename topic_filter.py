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



def _focused_topic(t):
    """Fifth review. Require a direct research task after the broad keyword pass."""
    def has(pattern):
        return re.search(r'\b(?:' + pattern + r')', t) is not None

    # Explicit transactions and price signals take priority over end-use words.
    if has(r'bidding|market clearing|multi block bids|offering strateg|market participation|'
           r'electricity markets?|power markets?|energy markets?|capacity market|spot market|'
           r'day ahead market|intraday market|ancillary service|regulation market|flexibility market|'
           r'energy trading|electricity trad|power trad|energy exchange|electricity spot|'
           r'peer to peer market|market design|market coupling|power exchange market|'
           r'electricity auction|electricity forward|electricity future|power contracts?|'
           r'bilateral contract|power purchase|contract.*settlement|multi market|'
           r'electricity pric|power pric|price forecast|locational marginal pric|tariff|'
           r'electricity carbon|electricity and carbon|cost compensation|direct renewable electricity supply'):
        if not has(r'energy market resilience|energy market.*uncertainty shock'):
            return ''

    # Protect the forecast target, even if equipment or end users also appear.
    if has(r'wind|solar|photovoltaic|pv\b|irradiance|renewable|multi energy complementary') and has(
            r'forecasting (?:of )?(?:\w+ ){0,3}(?:wind|solar|pv\b|photovoltaic|renewable)|'
            r'(?:wind|solar|pv|photovoltaic|renewable|power|generation|speed|direction|output|'
            r'irradiance|ramp events?) (?:forecast|predict|nowcast|probabilistic learning)|'
            r'prediction interval|scenario generation|ramp events? (?:prediction|forecast)|'
            r'(?:wind|solar|photovoltaic|pv|renewable) (?:power|generation|output|speed|energy)'
            r'(?: \w+){0,5} (?:forecast|predict|nowcast)|'
            r'wind speed scenario|uncertainty quantification in (?:wind|solar|pv)|'
            r'source load price forecast'):
        return ''
    if has(r'source load price forecast|wind.*reserve risk|reserve risk.*wind|'
           r'forecast.*(?:storage|dispatch|flexible energy)|(?:storage|dispatch).*forecast|'
           r'pv observability|power data correction.*photovoltaic|solar irradiance.*satellite'):
        return ''

    if has(r'run ?off|stream ?flow|river (?:flow|discharge)|inflow|water level|flood|'
           r'precipitation|rainfall|hydrolog|catchment|watershed|reservoir') and has(
            r'forecast|nowcast|predict|early warning|run ?off.*routing|routing.*run ?off|'
            r'(?:hydrolog\w*|watershed|catchment) (?:foundation |process\w* |conceptual )?model|'
            r'catchment hydrological process|precipitation estimation|flash flood simulation|'
            r'reservoir.*(?:operat|optimi|schedul|rule curve|water allocat)|'
            r'(?:operat|optimi|schedul|water allocat).*reservoir'):
        return ''
    if has(r'hydropower|hydro electric|pumped (?:hydro|storage)|cascade reservoirs?') and has(
            r'dispatch|schedul|generation|forecast|representat|joint operat|reservoir|'
            r'operation (?:rule|strateg|optimi)|optimal operation(?! trajectory)|water value|'
            r'hydrothermal|complementar|coordinated operation|peak shaving|electricity arbitrage'):
        return ''

    # Joint generation and renewable integration. Avoid matching a park or
    # industrial load merely because its electricity supply includes wind/PV.
    if has(r'industrial park|industrial loads?|flexible loads?|charging stations?') and has(
            r'under (?:wind|solar|pv|photovoltaic|renewable).*uncertaint'):
        return '用户侧与配网用能'
    if has(r'hydro (?:wind|solar|pv|photovoltaic|thermal)|wind hydro|hydrothermal|'
           r'wind (?:and )?(?:solar|pv|photovoltaic)|(?:solar|photovoltaic|pv) (?:and )?wind|'
           r'wind storage|renewable drought|renewable energy risk|low output event|'
           r'wind farm cut out|renewable energy consumption|surplus wind|wind integration|'
           r'wind power uncertainty|renewable energy bases|renewable rich power system|'
           r'(?:onshore|offshore).*and (?:onshore|offshore) wind'):
        return ''
    if has(r'wind|solar|photovoltaic|pv\b|renewable') and has(
            r'joint dispatch|co dispatch|generation schedul|power schedul|curtailment|'
            r'unit commitment|scenario reduction|complementarity|power ramp|'
            r'(?:dispatch|scheduling|operation|bids?) (?:of |for )?(?:a |an |the )?'
            r'(?:(?:offshore|onshore|hybrid|utility scale|large scale) )?(?:wind|solar|photovoltaic|pv|renewable)\b'
            r'(?! (?:hydrogen|geothermal|ammonia|heat|thermal|buildings?))|'
            r'(?:power plant|wind farm|solar farm).*(?:schedul|dispatch|optimal operation)'):
        return ''

    # Exclude peripheral applications before accepting generic dispatch terms.
    if has(r'frequency|voltage|stability|security space|control of|trajectory control|'
           r'cascading failure|fault|post contingency|restoration|extreme event|'
           r'operating envelope|dispatchable region|transmission switching|optimal power flow'):
        return '设备控制与电网安全'
    if has(r'hydrogen|ammonia|electrolyzer|heat and power|biogas|syngas|chemical|'
           r'multi energy|multi vector|geothermal|biomass|solid oxide'):
        return '工业工艺与多能系统'
    if has(r'electric vehicle|ev\b|charging station|swapping station|e hailing|microgrid|'
           r'building|residential|park\b|community|industrial|computing|data cent|mobile energy storage|'
           r'heat pump|power transportation|aluminum|distribution (?:network|energy system)'):
        return '用户侧与配网用能'
    if has(r'capacity expansion|planning|sizing|capacity configuration|compressed air|second life|'
           r'investment|techno economic|pumped thermal|tidal|coal fired|reliability assessment'):
        return '设备评估与扩建规划'
    if has(r'virtual power plant|reserve dispatch|power system dispatch|dispatch of power system|'
           r'power dispatch|dispatch for regionally interconnected power|'
           r'scenario reduction.*(?:dispatch|unit commitment|power system)'):
        return ''
    return '未直接涉及水风光预测、调度或电力市场'


def _high_selectivity(t):
    """Sixth review: distinguish the actual decision or prediction target."""
    def has(pattern):
        return re.search(r'\b(?:' + pattern + r')', t) is not None

    # Keep generation forecasts, reservoir operations and producer bids even
    # when the surrounding application also has a peripheral topic.
    if has(r'hydro wind|hydro solar|hydro pv|wind hydro|hydropower|cascade reservoirs?|'
           r'reservoir.*(?:schedul|operat|rule curve|optimi|inflow)|'
           r'(?:inflow|stream ?flow|run ?off|river discharge|water level) (?:forecast|predict)|'
           r'(?:predict|forecast)\w* (?:of )?(?:\w+ ){0,3}(?:inflow|stream ?flow|run ?off)|'
           r'(?:wind|solar|photovoltaic|pv|renewable) (?:power |generation |speed )?(?:forecast|predict|nowcast)|'
           r'(?:forecast|predict)\w* (?:of )?(?:(?:short|long|term|hourly|daily|distributed|offshore) ){0,3}'
           r'(?:wind|solar|photovoltaic|pv)\b|'
           r'(?:wind|solar|photovoltaic|renewable) (?:power |energy |storage )?(?:bidding|trading|offering)|'
           r'(?:electricity|power) price (?:forecast|predict)'):
        return ''

    if has(r'peer to peer|p2p trad|non wires alternative|local capacity market|reactive power|'
           r'charging (?:point|station)|electric (?:bus|vehicle)|industrial (?:park|load)|'
           r'production scheduling|energy communit|retail (?:electricity|power)|residential tariff|'
           r'neighbou?rhood batter|community (?:batter|storage)|virtual power plant|'
           r'post disaster restoration'):
        return '用户侧与地方市场'
    if has(r'hydrogen|power to gas|electroly[sz]|data cent|microgrid'):
        return '制氢、数据中心与微网'
    if has(r'hotspot identification|site selection|siting|economic potential|'
           r'project investment|investment in (?:power|generation)|fossil fuel pric|'
           r'capacity planning|system planning|joint planning|expansion planning|'
           r'optimi[sz]\w* (?:the )?size|optimal sizing|onshore and offshore wind') and not has(
            r'renewable drought|complementarity|low output event|scenario generation'):
        return '长期投资与资源评估'
    if has(r'frequency control|panel level optimi[sz]|spectral correction|'
           r'power data correction|bottleneck (?:component|identification)|'
           r'predispatch hazard|pollutant dispersion|air pollution|'
           r'(?:sensitivity analysis|learn to optimi[sz]e|solver|acceleration).*unit commitment|'
           r'unit commitment.*(?:sensitivity analysis|learn to optimi[sz]e|solver|acceleration)'):
        return '设备与通用调度算法'
    if has(r'power dispatch|reserve dispatch|economic dispatch') and not has(
            r'wind|solar|photovoltaic|renewable|storage|market|forecast|probabilistic prediction|'
            r'scenario generation|scenario reduction|hydro|interconnect'):
        return '通用电网调度'
    if has(r'(?:rainfall|precipitation) (?:forecast product|estimati)|'
           r'(?:flash )?flood (?:simulation|prediction|forecast|mapping)|'
           r'evapotranspiration (?:module|model)|earth observations?.*hydrolog|'
           r'long term (?:surface )?solar irradiance'):
        return '气象产品与局地灾害'
    return ''


def _energy_storage(t):
    # Storage takes priority over market, forecasting and dispatch crossovers.
    if re.search(r'\b(?:batter(?:y|ies)|bess(?:es)?|caes|aacaes|laes|phes|psh|pshps?|'
                 r'pumped (?:hydro\w*|storage)|energy storages?|power storages?|'
                 r'supercapacitors?|flywheels?)\b', t) or '储能' in t or '抽水蓄能' in t:
        return True
    # Water stored in conventional reservoirs is a hydrologic state.
    t = re.sub(r'\b(?:reservoir|water|groundwater|snow|soil moisture|flood|'
               r'end of (?:the )?period|terminal|initial|carryover|data|carbon) storage\b', '', t)
    if re.search(r'\b(?:wind|solar|thermal|pv|photovoltaic|hydrogen|electricity|grid|'
                 r'long duration|co located|standalone|shared|distributed) (?:and |plus )?storages?\b', t):
        return True
    if re.search(r'\b(?:reservoirs?|streamflow|runoff|inflows?|catchments?|watersheds?)\b', t):
        return False
    return bool(re.search(r'\bstorages?\b', t) and re.search(
        r'\b(?:markets?|bidding|offering|dispatch|arbitrage|power|electricity|'
        r'wind|solar|pv|photovoltaic|renewable|energy|grid|sizing|capacity)\b', t))


def electricity_carbon(title):
    """Additional title-only route. Never widen the original keyword list."""
    t = norm(title)

    def has(pattern):
        return re.search(r'\b(?:' + pattern + r')\b', t) is not None

    if not has(r'carbon|co2|co 2|emissions?|ghg|ets|cap and trade|allowance banking'):
        return False
    if _energy_storage(t) or re.match(
            r'^(?:\d{4} )?(?:index ieee|corrigendum|erratum|retract\w*|correction|author correction)\b', t):
        return False
    # Keep adjacent end uses, industrial processes and financial assets out of this route.
    if has(r'hydrogen|electroly[sz]\w*|ammonia|microgrids?|virtual power plants?|'
           r'industrial loads?|parks?|electric vehicles?|charging stations?|industrial parks?|buildings?|data cent\w*|'
           r'gasification|methanol|steel production|industrial processes|cement|combustion|'
           r'carbon nanotubes?|carbon fibers?|carbon materials?|carbon capture|'
           r'co2 capture|carbon sequestration|ccus|ccs|thermodynamic\w*|'
           r'life cycle|esg|corporate|stocks?|equities|green bonds?|carbon assets?|'
           r'portfolio\w*|green finance|carbon finance|financial markets?'):
        return False

    # Some tasks already identify the power sector without naming a technology.
    if has(r'unit commitment|scuc|economic dispatch|emissions? dispatch|'
           r'optimal power flow|[ad]copf|opf|locational marginal (?:prices?|pricing|emissions?)|'
           r'nodal electricity prices?|generation scheduling'):
        return True

    power = has(r'electricity|electric power|power (?:carbon|and carbon|systems?|grids?|networks?|markets?|'
                r'sectors?|industr\w*|generat\w*|plants?|stations?|companies|producers?|'
                r'dispatch|schedul\w*|trad\w*|exchanges?|prices?|pricing|pools?|supply)|'
                r'grid (?:carbon|emissions?|operation\w*|dispatch)|electric grids?|'
                r'generating (?:units?|companies)|generation companies|gencos?|power generators?|'
                r'green power|renewables|wind solar|wind and solar|pv generation|'
                r'hydropower|hydroelectric\w*|wind (?:farms?|power|generation)|'
                r'solar (?:power|generation)|photovoltaic\w*|renewable (?:power|energy|generation|generators?)')
    if not power:
        return False
    return has(r'markets?|clearing|coupl\w*|trad\w*|auctions?|bidding|settlement|'
               r'prices?|pricing|cost pass through|pass through|shadow (?:costs?|values?)|'
               r'green certificates?|renewable (?:energy |electricity )?certificates?|'
               r'allowances?|quotas?|permits?|allocation|banking|carryover|compliance|'
               r'cap and trade|ets|carbon taxes?|emissions? (?:caps?|limits?|budgets?)|'
               r'carbon (?:caps?|limits?|budgets?)|constrain\w*|dispatch\w*|schedul\w*|'
               r'operations?|curtailment|integration|accommodation|day ahead|'
               r'marginal (?:carbon |co2 |ghg )?emissions?|carbon (?:emissions? )?flows?|'
               r'(?:carbon|co2|ghg) emissions? (?:from|of|in) (?:the )?(?:electricity|power generation|power grids?)|'
               r'(?:carbon|co2|emissions?) (?:accounting|tracing|tracking|intensit\w*|factors?|'
               r'footprints?|measurement|estimation|quantification|attribution)|'
               r'(?:accounting|tracing|tracking|measuring|estimating|quantifying) (?:\w+ ){0,4}'
               r'(?:carbon|co2|emissions?)|grid carbon|carbon reduction|emissions? reduction')


def screen(title):
    t = norm(title)
    if _energy_storage(t):
        return '储能与抽水蓄能'
    return _prior_screen(t) or _focused_topic(t) or _high_selectivity(t)


def _prior_screen(t):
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
