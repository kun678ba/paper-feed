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
            'Frequency regulation market bidding with battery storage',
            'Interior point solver for chance-constrained AC optimal power flow',
            'Charging station location and demand response in electricity markets',
            'Day-ahead PV generation forecasting with bifacial arrays',
            'Wind power potential and electricity price forecasting',
            'Reservoir inflow prediction during urban floods',
            'Multi-stage dispatch of hydro-wind-solar integrated energy systems',
            'Post-disaster power restoration using virtual power plant bidding',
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
            'Load forecasting with state estimation',
            'Frequency response constraints in stochastic unit commitment',
            'Wind storage offering strategies in frequency regulation markets',
            'Optimal power flow with renewable uncertainty',
            'Hydro-wind-solar coordinated scheduling',
            'Battery storage sizing for voltage support',
            'Coordinated planning of grid-forming BESS for voltage support',
            'Electricity market participation of electric buses',
            'Microgrid energy scheduling with frequency control',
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
                      'Optimal sizing of energy storage systems for grid-forming wind turbines',
                      'Strategic bidding in electricity spot markets',
                      'Microgrid rescheduling with grid-forming mobile storage dispatch']:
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
                    for k,v in [('title',f'Forecast {i}'),('link',url),('guid',url),
                                ('pubDate','Tue, 01 Jan 2019 00:00:00 GMT')]:
                        ET.SubElement(el,k).text=v
                    history.update(dedup.hashes(dedup.item_ids(el)))
                ET.ElementTree(feed).write(monitor.output)
                dedup.save_history(history)
                rows=[('Photovoltaic module recycling pathways','https://example.org/recycling','solar power forecast'),
                      ('Revised paper','https://doi.org/10.1000/88',''),
                      ('Forecast—99','https://example.org/another-link',''),
                      ('Unseen paper','https://doi.org/10.2000/new','')]
                def run():
                    with patch.dict(os.environ,dict(GITHUB_STEP_SUMMARY='',PAPER_FIXTURES='')), \
                            patch.object(monitor,'read_source',return_value=(rows,'test')), \
                            patch.object(monitor,'matches',return_value=True),redirect_stdout(StringIO()):
                        monitor.build()
                run()
                first=monitor.output.read_bytes()
                articles=ET.fromstring(first).findall('channel/item')
                self.assertEqual(len(articles),monitor.MAX_ITEMS)
                self.assertEqual(articles[0].findtext('title'),'Unseen paper')
                self.assertFalse(any(x.findtext('title')==f'Forecast {oldest}' for x in articles))
                self.assertEqual(dedup.load_history(), history|dedup.hashes(dedup.item_ids(articles[0])))
                rows.extend([('Changed title',f'https://dx.doi.org/10.1000/{oldest}',''),
                             (f'Forecast {oldest}','https://example.org/new-location','')])
                run()
                self.assertEqual(first,monitor.output.read_bytes())
            finally:
                os.chdir(olddir)


if __name__=='__main__':
    unittest.main()
