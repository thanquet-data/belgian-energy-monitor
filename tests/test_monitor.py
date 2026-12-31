import unittest
from unittest.mock import Mock, patch

import pandas as pd
import requests

from scripts.analyze import PAIRS, compare, summarize
from scripts.fetch_data import boundaries, download, get, ZONE


def sample(monday="2026-12-28"):
    start, end = boundaries(pd.Timestamp(monday, tz=ZONE))[-2:]
    ticks = pd.date_range(start, end, freq="15min", inclusive="left")
    frame = pd.MultiIndex.from_product([ticks.tz_convert("UTC").astype(str), PAIRS],
                                       names=["datetime", "fueltypeentsoe"]).to_frame(index=False)
    frame["fueltypepublication"] = frame.fueltypeentsoe.map(PAIRS)
    return frame.assign(resolutioncode="PT15M", generatedpower=1000.), start, end


class Monitor(unittest.TestCase):
    def test_energy(self):
        w = summarize(*sample())
        self.assertEqual(w["daily"], [288]*7)
        self.assertEqual(w["total"], 2016)
        self.assertEqual(w["mix"]["Water"], 336)
        self.assertEqual(w["wind"], 336)
        self.assertEqual(w["share"], 25)
        self.assertEqual(compare(15, 10), 50)
        self.assertIsNone(compare(1, 0))

    def test_clocks(self):
        for end, hours in [("2026-03-30", 167), ("2026-10-26", 169)]:
            w = summarize(*sample(end))
            self.assertEqual(w["intervals"], hours*4)
            self.assertEqual(w["total"], hours*12)
            self.assertEqual(w["daily"][-1], (hours-144)*12)

    def test_bad_values(self):
        f, a, b = sample()
        for field, value in [("generatedpower", -1), ("resolutioncode", "PT1H"),
                             ("fueltypepublication", "Total"), ("datetime", b.isoformat())]:
            bad = f.copy()
            bad.loc[0, field] = value
            with self.assertRaises(ValueError):
                summarize(bad, a, b)
        with self.assertRaises(ValueError):
            summarize(pd.concat([f, f.iloc[:1]]), a, b)

    def test_gaps(self):
        f, a, b = sample()
        self.assertIsNone(summarize(f.iloc[12:], a, b))
        f.loc[4, "generatedpower"] = None
        w = summarize(f, a, b)
        self.assertEqual(w["readings"], 8063)
        self.assertEqual(w["total"], 2015.75)
        f.loc[0, "generatedpower"] = None
        self.assertIsNone(summarize(f, a, b))

    def test_exports(self):
        f, a, b = sample()
        session = Mock()
        response = session.get.return_value
        for n, body in [(0,b""), (1,b"x;y\n1;2"), (2,f.head(1).to_csv(sep=";", index=False).encode())]:
            response.json.return_value = {"total_count": n}
            response.content = body
            with self.assertRaises(ValueError):
                download(session, a, b)

    def test_sparse_day_cannot_head_report(self):
        f, a, b = sample()
        f.loc[(f.index < 96*12) & f.fueltypeentsoe.eq("Wind Offshore"), "generatedpower"] = None
        self.assertFalse(summarize(f, a, b)["all_days"])

    @patch("scripts.fetch_data.time.sleep")
    def test_timeout(self, sleep):
        client = Mock()
        client.get.side_effect = requests.Timeout()
        with self.assertRaises(requests.Timeout):
            get(client, "/records")
        self.assertEqual(client.get.call_count, 3)
