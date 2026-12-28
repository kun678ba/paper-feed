import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from pathlib import Path
import dedup


class Dedup(unittest.TestCase):
    def test_broader_carbon_route(self):
        from monitor import is_selected
        from topic_filter import electricity_carbon
        for title in [
            'Decarbonization Effect of Interregional Green Power Transaction: Analysis Based on the Market Equilibrium Model',
            'Decarbonisation of the electricity sector',
            'Electricity-carbon coordination',
            'Heatwave effects on emissions in interconnected power systems',
            'Low-carbon dispatch',
            'Emission-constrained dispatch',
            'Net-zero electricity',
            'Greenhouse gas mitigation in the power sector',
            'Interactions between carbon trading and green certificates',
        ]:
            with self.subTest(title=title):
                self.assertTrue(electricity_carbon(title))
                self.assertTrue(is_selected(title, ''))
        for title in [
            'Decarbonization of steel production using renewable electricity',
            'Stock portfolios and carbon markets in the electricity sector',
            'Battery storage for power sector decarbonisation',
            'Pumped storage hydropower for a net zero power system',
            'Industrial decarbonization with hydrogen',
            'Carbon flows in wetland ecosystems',
            'Power system reliability',
            'Carbon price dynamics',
        ]:
            with self.subTest(title=title):
                self.assertFalse(electricity_carbon(title))

    def test_electricity_carbon(self):
        from monitor import is_selected
        from topic_filter import electricity_carbon
        for title in [
            'Joint clearing of electricity and carbon markets',
            'Carbon constrained unit commitment',
            'Economic dispatch under carbon emission constraints',
            'Carbon allowance allocation for power generation companies',
            'Allowance banking and compliance for power producers in the EU ETS',
            'Bidding of hydropower producers in emissions trading',
            'Carbon cost pass-through to wholesale electricity prices',
            'Carbon emission flow in power networks',
            'Marginal carbon emissions in power systems',
            'Locational marginal emissions in ACOPF',
            'CO₂ intensity of electricity generation',
            'Carbon accounting for thermal power plants',
            'Electricity, carbon and green certificate market equilibrium',
            'Wind curtailment under carbon caps in power systems',
        ]:
            with self.subTest(title=title):
                self.assertTrue(electricity_carbon(title))
                self.assertTrue(is_selected(title, ''))
        for title in [
            'Carbon price forecasting in the EU ETS',
            'Financial markets and carbon assets',
            'National carbon emission budgets and economic growth',
            'ESG and corporate carbon accounting',
            'Carbon capture for thermal power plants',
            'Carbon accounting for steel production',
            'Low carbon unit commitment with battery storage',
            'Carbon allowance trading with pumped storage hydropower',
            'Low carbon scheduling of power-hydrogen integrated energy systems',
            'Corrigendum: Carbon emission flow in power networks',
            'Waste gasification under electricity, CO2 and methanol price uncertainty',
            'Carbon dioxide power cycles for industrial heat recovery',
        ]:
            with self.subTest(title=title):
                self.assertFalse(electricity_carbon(title))
                self.assertFalse(is_selected(title, 'electricity and carbon markets'))

    def test_storage_exclusion(self):
        from topic_filter import screen
        for title in [
            'Optimal operation strategy for AA-CAES in joint energy and regulation markets',
            'Market-based storage dispatch and capacity accreditation in electricity markets',
            'Forecast-informed operation of pumped storage hydropower',
            'Frequency regulation market bidding with battery storage',
            'Wind storage offering strategies in frequency regulation markets',
            'Joint bidding of wind-solar-thermal-storage aggregators',
            'Optimal dispatch of hydro-wind-solar systems with BESS',
            'Energy storage bidding with reservoir inflow forecasts',
            'Electricity price forecasting for grid-scale batteries',
            'Source-load-price forecasting and coordinated storage optimization in integrated energy systems',
        ]:
            self.assertTrue(screen(title), title)
        for title in [
            'Endogenous end-of-period storage decisions for 10-day reservoir drought operation under forecast uncertainty',
            'Hydropower scheduling under reservoir storage constraints',
            'Reservoir inflow forecasting with terrestrial water storage data',
            'Wind and solar power forecasting for the day-ahead market',
        ]:
            self.assertFalse(screen(title), title)

    def test_high_selectivity(self):
        from topic_filter import screen
        for title in [
            'Electricity market bidding for an industrial park under PV uncertainty',
            'Charging station location and demand response in electricity markets',
            'Post-disaster power restoration using virtual power plant bidding',
            'Electricity market participation of electric buses',
            'Optimal bidding of energy communities in the day-ahead market',
            'Offshore wind integration through hydrogen blending',
            'Joint planning of renewable-rich power systems',
            'Frequency control of a hybrid wind-solar-storage station',
            'Satellite-based precipitation estimation over mountainous catchments',
            'Multi-stage reserve dispatch using hazard scenarios',
            'Impact of panel-level optimizers on forecasting performance of rooftop PV',
        ]:
            self.assertTrue(screen(title), title)
        for title in [
            'Optimal bidding of hydro-wind-solar systems in the day-ahead market',
            'Electricity price forecasting with fossil fuel prices',
            'Reservoir inflow forecasting using precipitation forecast products',
            'Joint power dispatch of hydro-wind-solar systems under uncertainty',
            'Hydropower scheduling with flood forecasting',
            'Coordinated electricity and carbon markets for renewable energy',
        ]:
            self.assertFalse(screen(title), title)

    def test_focused_review(self):
        from topic_filter import screen
        for title in [
            'Interior point solver for chance-constrained AC optimal power flow',
            'Load forecasting with state estimation',
            'Frequency response constraints in stochastic unit commitment',
            'Optimal power flow with renewable uncertainty',
            'Battery storage sizing for voltage support',
            'Coordinated planning of grid-forming BESS for voltage support',
            'Microgrid energy scheduling with frequency control',
            'Optimal sizing of energy storage systems for grid-forming wind turbines',
            'Microgrid rescheduling with grid-forming mobile storage dispatch',
            'Optimal operation trajectory control of pumped storage',
            'Coordinated dispatch of an industrial park under wind and photovoltaic uncertainty',
            'Green hydrogen production scheduling in a chemical plant',
            'Attribution of flood changes under climate change',
            'Wind resource assessment for long-term investment',
        ]:
            self.assertTrue(screen(title), title)
        for title in [
            'Scheduling of cascade reservoirs with wind and solar power',
            'Joint wind and solar power forecasting in a microgrid',
            'Runoff forecasting in mountain catchments',
            'Wind power trading under imbalance penalties',
        ]:
            self.assertFalse(screen(title), title)

    def test_third_review(self):
        from topic_filter import screen
        for title in [
            'Adaptive coordination of heterogeneous electrolyzers',
            'Control algorithm for frequency regulation with battery energy storage',
            'Scalable interior-point solver for AC optimal power flow',
            'Optimal siting of urban fast-charging stations',
            'Optimal power flow dispatching for railway traction power supply',
            'Thermal power prediction for a PVT collector',
            'Long-term photovoltaic generation potential in cities',
            'Urban stormwater runoff estimation with machine learning',
        ]:
            self.assertTrue(screen(title), title)
        for title in [
            'Joint dispatch of hydropower and heterogeneous electrolyzers',
            'Day-ahead PV generation forecasting with bifacial arrays',
            'Wind power potential and electricity price forecasting',
            'Reservoir inflow prediction during urban floods',
            'Multi-stage dispatch of hydro-wind-solar integrated energy systems',
        ]:
            self.assertFalse(screen(title), title)

    def test_second_review(self):
        from topic_filter import screen
        for title in [
            'Sandstone reservoir pore structure and control',
            'Rooftop photovoltaic panel segmentation using imagery',
            'Cross-regional computing power dispatching and corporate ESG',
            'Carbon market regulation and corporate cost of debt',
            'Wind farm frequency regulation using adaptive control',
            'Frequency response prediction in large power systems',
            'Rapid power flow calculation in distribution systems',
            'Grid monitoring via robust state estimation',
            'Pumped storage inlet flow separation prediction',
            'Electric buses and their charging cost',
            'Corrigendum to economic dispatch in power systems',
        ]:
            self.assertTrue(screen(title), title)
        for title in [
            'Day-ahead wind power forecasting under grid communication faults',
            'Reservoir inflow prediction with soil moisture data',
            'Hydro-wind-solar coordinated scheduling',
        ]:
            self.assertFalse(screen(title), title)

    def test_reviewed_topics(self):
        from topic_filter import screen
        for title in ['Photovoltaic module recycling pathways',
                      'Axial drivetrain load amplification in a wind turbine',
                      'Nitrate removal from groundwater',
                      'Small-signal stability of grid-forming converters',
                      'Thermodynamic performance of a heat exchanger']:
            self.assertTrue(screen(title), title)
        for title in ['Forecasting wind and solar power ramp events',
                      'Water-level forecast reliability for hydropower generation',
                      'Strategic bidding in electricity spot markets']:
            self.assertFalse(screen(title), title)

    def test_link_variants(self):
        a = dedup.identifiers('Old', 'https://www.sciencedirect.com/science/article/pii/S0123456789012345')
        b = dedup.identifiers('New', 'https://linkinghub.elsevier.com/retrieve/pii/S0123-4567(89)01234-5')
        self.assertIn('pii:s0123456789012345',a & b)
        self.assertTrue(dedup.identifiers('A','https://doi.org/10.1111%2FX?ref=old') &
                        dedup.identifiers('B',doi='doi:10.1111/x'))
        self.assertTrue(dedup.identifiers('Solar–wind <i>forecasting</i>') &
                        dedup.identifiers('SOLAR wind forecasting!'))
        self.assertFalse(dedup.identifiers('Solar wind forecasting I') &
                         dedup.identifiers('Solar wind forecasting II'))

    def test_incomplete_index_fails_closed(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as td:
            path=Path(td)/'published.sha256'
            for value in ('', 'incomplete'):
                path.write_text(value)
                with self.assertRaises(ValueError):
                    dedup.load_history(path)

    def test_empty_feed_after_archive(self):
        import monitor
        olddir = Path.cwd()
        with tempfile.TemporaryDirectory(dir=olddir) as td:
            try:
                os.chdir(td)
                raw = (f'<rss version="2.0"><channel><title>Feed</title><link>{monitor.home}</link>'
                       '<description>Archive</description></channel></rss>').encode()
                monitor.output.write_bytes(raw)
                history = dedup.hashes(dedup.identifiers('Wind power forecast', 'https://doi.org/10.1000/1'))
                dedup.save_history(history)
                rows = [('Wind power forecast', 'https://example.org/moved', ''),
                        ('Revised wind power forecast', 'https://doi.org/10.1000/1', '')]
                with patch.dict(os.environ,dict(GITHUB_STEP_SUMMARY='',PAPER_FIXTURES='')), \
                        patch.object(monitor,'read_source',return_value=(rows,'test')), \
                        patch.object(monitor,'matches',return_value=True),redirect_stdout(StringIO()):
                    monitor.build()
                    self.assertEqual(monitor.output.read_bytes(),raw)
                    self.assertEqual(dedup.load_history(),history)
                    rows.append(('New wind power forecast','https://doi.org/10.1000/2',''))
                    monitor.build()
                    monitor.build()
                    self.assertEqual([x.text for x in ET.parse(monitor.output).findall('channel/item/guid')],
                                     ['https://doi.org/10.1000/2'])
                    self.assertTrue(history <= dedup.load_history())
            finally:
                os.chdir(olddir)

    def test_publication(self):
        import monitor
        olddir = Path.cwd()
        with tempfile.TemporaryDirectory(dir=olddir) as td:
            try:
                os.chdir(td)
                feed = ET.Element('rss',version='2.0')
                ch = ET.SubElement(feed,'channel')
                ET.SubElement(ch,'link').text = monitor.home
                history = set()
                self.assertEqual(monitor.MAX_ITEMS, 10_000)
                oldest = monitor.MAX_ITEMS - 1
                for i in range(monitor.MAX_ITEMS):
                    el=ET.SubElement(ch,'item')
                    url=f'https://doi.org/10.1000/{i}'
                    for k,v in [('title',f'Wind power forecast {i}'),('link',url),('guid',url),
                                ('pubDate','Tue, 01 Jan 2019 00:00:00 GMT')]:
                        ET.SubElement(el,k).text=v
                    history.update(dedup.hashes(dedup.item_ids(el)))
                ET.ElementTree(feed).write(monitor.output)
                dedup.save_history(history)
                rows=[('Photovoltaic module recycling pathways','https://example.org/recycling','solar power forecast'),
                      ('Revised wind power forecast','https://doi.org/10.1000/88',''),
                      ('Wind power forecast—99','https://example.org/another-link',''),
                      ('Unseen wind power forecast','https://doi.org/10.2000/new','')]
                def run():
                    with patch.dict(os.environ,dict(GITHUB_STEP_SUMMARY='',PAPER_FIXTURES='')), \
                            patch.object(monitor,'read_source',return_value=(rows,'test')), \
                            patch.object(monitor,'matches',return_value=True),redirect_stdout(StringIO()):
                        monitor.build()
                run()
                first=monitor.output.read_bytes()
                articles=ET.fromstring(first).findall('channel/item')
                self.assertEqual(len(articles),monitor.MAX_ITEMS)
                self.assertEqual(articles[0].findtext('title'),'Unseen wind power forecast')
                self.assertFalse(any(x.findtext('title')==f'Wind power forecast {oldest}' for x in articles))
                self.assertEqual(dedup.load_history(), history|dedup.hashes(dedup.item_ids(articles[0])))
                rows.extend([('Changed wind power forecast',f'https://dx.doi.org/10.1000/{oldest}',''),
                             (f'Wind power forecast {oldest}','https://example.org/new-location','')])
                run()
                self.assertEqual(first,monitor.output.read_bytes())
            finally:
                os.chdir(olddir)


if __name__=='__main__':
    unittest.main()
