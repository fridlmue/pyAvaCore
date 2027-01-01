import copy
import datetime
import json
import io
import re
from unittest import mock
import xml.etree.ElementTree as ET
from urllib.error import HTTPError
from tests import SnowTest
from avacore.avabulletin import Elevation
import avacore.fpdf
import avacore.processor_AD
import avacore.processor_caamlv6
import avacore.processor_ES_CT
import avacore.processor_CZ
import avacore.processor_ES
import avacore.processor_FI
import avacore.processor_FR
import avacore.processor_IS
import avacore.processor_IT_Livigno
import avacore.processor_IT_MeteoMont
import avacore.processor_NO
import avacore.processor_PL
import avacore.processor_PL_12
import avacore.processor_RO
import avacore.processor_SE
import avacore.processor_UA
import avacore.processor_GB
from avacore.pyAvaCore import BulletinProvider
from avacore.png import png


class TestAll(SnowTest):
    def test_CZ_no_danger_level(self):
        data = json.loads(self._json.with_name("test_CZ.json").read_text("utf-8"))
        data[0]["warning_level"] = 0
        bulletins = avacore.processor_CZ.Processor().parse_json("CZ", data)
        self.assertEqual([], bulletins[0].dangerRatings)
        self.assertTrue(bulletins[0].avalancheActivity.comment)
        self.assertEqual("moderate", bulletins[1].dangerRatings[0].mainValue)

    def test_AD(self):
        processor = avacore.processor_AD.Processor()
        self._test_processor(processor, "AD")

    def test_AD_2022_12(self):
        processor = avacore.processor_AD.Processor()
        self._test_processor(processor, "AD")

    def test_albina_2023_03_14(self):
        processor = avacore.processor_caamlv6.Processor2022()
        self._test_processor(processor, "AT-07")

    def test_albina_2023_11_27(self):
        processor = avacore.processor_caamlv6.Processor()
        self._test_processor(processor, "IT-21")

    def test_albina_2026_11_30(self):
        processor = avacore.processor_caamlv6.Processor()
        bulletins = self._test_processor(processor, "AT-07")
        albina = bulletins[0].customData["ALBINA"]
        self.assertEqual(albina["mainDate"], "2026-11-30")
        self.assertIn("bulletinPhotos", albina)
        self.assertIn("tendencyProgression", albina)

    def test_CH_2023_11_27(self):
        processor = avacore.processor_caamlv6.Processor()
        self._test_processor(processor, "CH")

    def test_CH_2023_12_19(self):
        processor = avacore.processor_caamlv6.Processor()
        self._test_processor(processor, "CH")

    def test_ES_CT(self):
        processor = avacore.processor_ES_CT.Processor()
        self._test_processor(processor, "ES-CT-L")

    def test_ES_CT_2026_02_28(self):
        processor = avacore.processor_ES_CT.Processor()
        self._test_processor(processor, "ES-CT-L")

    def test_ES_CT_distribution(self):
        data = self._fixture("png").read_bytes()
        aspects, elevation = avacore.processor_ES_CT.parse_distribution(data)
        self.assertEqual(aspects, ["N", "NE", "E", "W", "NW"])
        self.assertEqual(elevation, Elevation(lowerBound="2100"))

    def test_ES_CT_distribution_band(self):
        data = self._fixture("png").read_bytes()
        aspects, elevation = avacore.processor_ES_CT.parse_distribution(data)
        self.assertEqual(aspects, ["NE", "E", "SE", "S"])
        self.assertEqual(elevation, Elevation(lowerBound="2100"))

    def test_ES_CT_danger_elevations(self):
        parse = avacore.processor_ES_CT.parse_danger_elevations
        self.assertEqual(
            parse("MARCAT (3) per damunt de 2.200 m.\nMODERAT (2) per sota."),
            {3: Elevation(lowerBound="2200"), 2: Elevation(upperBound="2200")},
        )
        self.assertEqual(
            parse("FEBLE (1) per sota de 2.400 m\nMODERAT (2) per damunt\n"),
            {1: Elevation(upperBound="2400"), 2: Elevation(lowerBound="2400")},
        )
        self.assertEqual(
            parse(
                "MARCAT (3), per damunt del límit del bosc.\nMODERAT (2), a la resta."
            ),
            {3: Elevation(lowerBound="treeline"), 2: Elevation(upperBound="treeline")},
        )
        self.assertEqual(
            parse("LIMITADO (2) por encima de 2.200 m.\nDÉBIL (1) por debajo."),
            {2: Elevation(lowerBound="2200"), 1: Elevation(upperBound="2200")},
        )
        # time-of-day and next-day splits are not elevation splits
        self.assertEqual(parse("MODERAT (2) dimarts.\nMARCAT (3) dimecres."), {})
        self.assertEqual(parse("MODERAT (2) a migdia,\nFEBLE (1) la resta"), {})
        self.assertEqual(parse(None), {})

    def test_ES_CT_process_bulletin(self):
        fixtures = self._fixture().parent
        data = json.loads(
            (fixtures / "test_ES_CT_2026_02_28.json").read_text(encoding="utf-8")
        )
        data_ca = copy.deepcopy(data)
        data_ca[0]["perill_text"] = (
            "MODERAT (2) per sobre de 2.200 m.\nFEBLE (1) per sota."
        )
        data[0]["grau_perill_secundari"] = "1"
        # texts are missing in English
        data[0]["text_estat_mantell"] = None
        data_ca[0]["text_estat_mantell"] = "Mantell nival"
        png = (fixtures / "test_ES_CT_distribution.png").read_bytes()
        urls = []

        def fetch_json(url, headers):
            urls.append(url)
            return data_ca if url.endswith(";1") else data

        def urlopen(url):
            urls.append(url)
            return mock.MagicMock(
                __enter__=lambda s: io.BytesIO(png), __exit__=lambda *a: None
            )

        processor = avacore.processor_ES_CT.Processor()
        processor.url = (
            "https://bpa.icgc.cat/api/apiext/butlletiglobal?values=2026-02-28;3"
        )
        with (
            mock.patch.object(processor, "_fetch_json", side_effect=fetch_json),
            mock.patch.object(avacore.processor_ES_CT, "urlopen", side_effect=urlopen),
        ):
            bulletins = processor.process_bulletin("ES-CT-L")
        self.assertIn(
            "https://bpa.icgc.cat/butlletigenerator/assets/Distribucio_2026-02-28_Zona_1_Situacio_2.png",
            urls,
        )
        bulletin = bulletins.bulletins[0]
        self.assertEqual(
            [(r.mainValue, r.elevation) for r in bulletin.dangerRatings],
            [
                ("moderate", Elevation(lowerBound="2200")),
                ("low", Elevation(upperBound="2200")),
            ],
        )
        self.assertEqual("Mantell nival", bulletin.avalancheActivity.comment)
        problem = bulletin.avalancheProblems[0]
        self.assertEqual(problem.aspects, ["N", "NE", "E", "W", "NW"])
        self.assertEqual(problem.elevation, Elevation(lowerBound="2100"))
        self.assertEqual(problem.avalancheSize, 1)

    def test_CZ(self):
        processor = avacore.processor_CZ.Processor()
        self._test_processor(processor, "CZ")

    def _es_processor(self, fixture):
        pdf = (self._fixture("pdf").parent / fixture).read_bytes()
        processor = avacore.processor_ES.Processor()
        processor._fetch_pdf = lambda url: pdf
        return processor

    def test_ES_NA(self):
        self._test_processor(self._es_processor("test_ES_NA.pdf"), "ES-NA")

    def test_ES_PE(self):
        # danger levels split by elevation, tables for the following days
        self._test_processor(self._es_processor("test_ES_PE.pdf"), "ES-PE")

    def test_ES_off_season(self):
        processor = self._es_processor("test_ES_off_season.pdf")
        with self.assertLogs(level="WARNING"):
            bulletins = processor.process_bulletin("ES-GU")
        self.assertEqual([], bulletins.bulletins)

    def test_ES_danger_ratings(self):
        pdf = (self._fixture("pdf").parent / "test_ES_PE.pdf").read_bytes()
        page = avacore.fpdf.read_pages(pdf)[0]
        sections = avacore.processor_ES.read_sections(page)
        parse = avacore.processor_ES.parse_danger_ratings
        # 2 above 1800m, 1 below
        by_elevation = sections[0].distribution()
        # 2, increasing to 3 at night
        by_time = sections[1].distribution()
        self.assertEqual(
            [("earlier", "moderate"), ("later", "considerable")],
            [(r.validTimePeriod, r.mainValue) for r in parse([3, 2], by_time)],
        )
        self.assertEqual(
            [("1800", None, "high"), (None, "1800", "moderate")],
            [
                (r.elevation.lowerBound, r.elevation.upperBound, r.mainValue)
                for r in parse([4, 2], by_elevation)
            ],
        )
        # use the maximum if the distribution is unknown
        with self.assertLogs(level="WARNING"):
            ratings = parse([3, 2], sections[2].distribution())
        self.assertEqual(["considerable"], [r.mainValue for r in ratings])

    def test_ES_elevation(self):
        width, left, top = 150, 86, 35
        digits = avacore.processor_ES.DIGITS

        def image(text):
            rows = [bytearray(b"\xff" * 3 * width) for _ in range(115)]
            for n, digit in enumerate(text):
                for i, darkness in enumerate(digits.get(digit, "90" * 70)):
                    x, y = left + 10 * n + i % 10, top + i // 10
                    value = 255 - int(darkness) * 28
                    rows[y][3 * x : 3 * x + 3] = bytes([value] * 3)
            return avacore.fpdf.Image(0, 0, width, 115, rows)

        parse = avacore.processor_ES.parse_elevation
        for text in ("1800", "2200", "1950", "2347", "1600"):
            self.assertEqual(text, parse(image(text), left, top))
        for text in ("9999", "1?00", "900"):
            with self.assertLogs(level="WARNING"):
                self.assertIsNone(parse(image(text), left, top))

    def test_FI(self):
        processor = avacore.processor_FI.Processor()
        processor.raw_data = io.BytesIO(self._fixture("png").read_bytes())
        self._test_processor(processor, "FI")

    def test_FI_danger_colors(self):
        fixture = self._fixture("png").parent / "test_FI.png"
        for color, rating in avacore.processor_FI.danger_colors.items():
            width, height, px, _ = png.Reader(filename=str(fixture)).read()
            px = [bytearray(row) for row in px]
            for _, _, x, y in avacore.processor_FI.fi_regions:
                x -= 35
                px[y + 10][3 * x : 3 * x + 3] = color
            data = io.BytesIO()
            png.Writer(width, height, greyscale=False).write(data, px)
            processor = avacore.processor_FI.Processor()
            processor.raw_data = data
            bulletins = processor.process_bulletin("FI").bulletins
            self.assertEqual(
                [[rating]] * 6,
                [[r.mainValue for r in b.dangerRatings] for b in bulletins],
            )

    def test_FI_layout_changed(self):
        # map of 2023 with symbols at different positions
        data = self._fixture("png").read_bytes()
        processor = avacore.processor_FI.Processor()
        processor.raw_data = io.BytesIO(data)
        with self.assertRaisesRegex(ValueError, "map layout changed"):
            processor.process_bulletin("FI")
        _, _, px, _ = png.Reader(bytes=data).read()
        self.assertEqual(
            datetime.datetime(2023, 2, 3, 15, 22),
            avacore.processor_FI.parse_updated(list(px)),
        )

    def test_FI_read_glyphs(self):
        glyphs = avacore.processor_FI.GLYPHS
        for gap in (0, 1, 2):
            for text in ("04.07.2028", "14:44", "19:56", "23:37"):
                columns = [c for char in text for c in glyphs[char] + [0] * gap]
                self.assertEqual(text, avacore.processor_FI.read_glyphs(columns))
        with self.assertRaises(ValueError):
            avacore.processor_FI.read_glyphs([0xFFFFF] * 13)

    def test_FR(self):
        processor = avacore.processor_FR.Processor()
        self._test_processor(processor, "FR")

    def _parse_FR(self, *replacements):
        xml = self._fixture("xml").with_name("test_FR.xml").read_text(encoding="utf-8")
        for pattern, replacement in replacements:
            xml, count = re.subn(pattern, replacement, xml, count=1)
            self.assertEqual(1, count)
        root = ET.fromstring(xml.encode("utf-8"))
        return avacore.processor_FR.Processor().parse_xml("FR", root)[0]

    def test_FR_problems(self):
        bulletin = self._parse_FR(
            ("<STABILITE>", '<STABILITE><SitAvalTyp SAT1="2" SAT2="4"/>'),
            ("(?s)<RESUME>.*?</RESUME>", "<RESUME>Plaques</RESUME>"),
        )
        self.assertEqual(
            ["wind_slab", "wet_snow"],
            [p.problemType for p in bulletin.avalancheProblems],
        )
        # the summary is kept in addition to the text
        self.assertEqual("Plaques", bulletin.avalancheActivity.highlights)
        self.assertTrue(bulletin.avalancheActivity.comment)

    def test_FR_later_danger_ratings(self):
        # only the lower part increases during the day
        bulletin = self._parse_FR(
            (
                "<RISQUE [^>]*>",
                '<RISQUE RISQUE1="2" EVOLURISQUE1="3" LOC1="&lt;1800" ALTITUDE="1800" '
                'RISQUE2="3" EVOLURISQUE2="" LOC2="&gt;1800" />',
            )
        )
        self.assertEqual(
            [
                ("earlier", "<1800", "moderate"),
                ("earlier", ">1800", "considerable"),
                ("later", "<1800", "considerable"),
                ("later", ">1800", "considerable"),
            ],
            [
                (r.validTimePeriod, r.elevation.toString(), r.mainValue)
                for r in bulletin.dangerRatings
            ],
        )

    def test_FR_skips_missing_massifs(self):
        xml = (self._fixture("xml").parent / "test_FR.xml").read_text(encoding="utf-8")

        def fetch_url(url, headers):
            if url.endswith("BRA_4.xml"):
                raise HTTPError(url, 404, "Not Found", {}, None)
            return xml

        processor = avacore.processor_FR.Processor()
        processor.url = "https://example.com/BRA_{micro_region}.xml"
        with (
            mock.patch.object(avacore.processor_FR, "fr_regions", ["FR-01", "FR-04"]),
            mock.patch.object(processor, "_fetch_url", side_effect=fetch_url),
        ):
            bulletins = processor.process_bulletin("FR")
        self.assertEqual(len(bulletins.bulletins), 1)
        self.assertTrue(processor.raw_data.startswith("<ROOT>"))

    def test_FR_propagates_other_http_errors(self):
        def fetch_url(url, headers):
            raise HTTPError(url, 500, "Server Error", {}, None)

        processor = avacore.processor_FR.Processor()
        processor.url = "https://example.com/BRA_{micro_region}.xml"
        with mock.patch.object(processor, "_fetch_url", side_effect=fetch_url):
            with self.assertRaises(HTTPError):
                processor.process_bulletin("FR")

    def test_GB(self):
        processor = avacore.processor_GB.Processor()
        self._test_processor(processor, "GB")

    def test_IS(self):
        processor = avacore.processor_IS.Processor()
        bulletins = self._test_processor(processor, "IS")
        # one bulletin per day within validFrom and validTo
        self.assertEqual(
            ["2026-12-30", "2026-12-31", "2027-01-01", "2027-01-02"],
            sorted(d.isoformat() for d in bulletins.main_dates()),
        )

    def test_IS_danger_changes(self):
        forecast = json.loads(self._json.with_name("test_IS.json").read_text("utf-8"))[
            0
        ]
        days = ["2026-12-30", "2026-12-31", "2027-01-01", "2027-01-02"]
        dangers = ["Stable", "Poor", "NoForecast", "Unstable"]
        forecast["dangers"] = {f"{d}T00:00:00": v for d, v in zip(days, dangers)}
        with self.assertLogs(level="WARNING"):
            bulletins = avacore.processor_IS.Processor().parse_json("IS", [forecast])
        self.assertEqual(
            {"2026-12-30": "low", "2026-12-31": "high", "2027-01-02": "very_high"},
            {
                b.main_date().isoformat(): b.dangerRatings[0].mainValue
                for b in bulletins.bulletins
            },
        )

    def test_IS_off_season(self):
        processor = avacore.processor_IS.Processor()
        processor.url = BulletinProvider.get("IS", lang="en").url
        urls = []

        def fetch_url(url, headers):
            urls.append(url)
            return ""  # HTTP 204

        processor._fetch_url = fetch_url
        with self.assertLogs(level="WARNING"):
            bulletins = processor.process_bulletin("IS")
        self.assertEqual([], bulletins.bulletins)
        self.assertEqual(5, len(set(urls)))

    def test_IT_Livigno(self):
        processor = avacore.processor_IT_Livigno.Processor()
        bulletins = self._test_processor(processor, "IT-25-SO-LI")
        self.assertEqual("2022-12-18", bulletins.main_date().isoformat())

    def test_IT_Livigno_2024(self):
        processor = avacore.processor_IT_Livigno.Processor()
        bulletins = self._test_processor(processor, "IT-25-SO-LI")
        self.assertEqual("2024-12-01", bulletins.main_date().isoformat())

    def test_IT_MeteoMont(self):
        processor = avacore.processor_IT_MeteoMont.Processor()
        processor.add_eaws_id = True
        bulletins = self._test_processor(processor, "IT-MeteoMont")
        self.assertEqual("2022-12-12", bulletins.main_date().isoformat())
        self.assertEqual(
            ["2022-12-12", "2022-12-13", "2022-12-14", "2022-12-15"],
            sorted([d.isoformat() for d in bulletins.main_dates()]),
        )

    def test_IT_MeteoMont_2026_12_25(self):
        # separate forecasts above/below quotaFascia
        processor = avacore.processor_IT_MeteoMont.Processor()
        bulletins = self._test_processor(processor, "IT-MeteoMont")
        self.assertEqual("2026-12-25", bulletins.main_date().isoformat())
        ratings = bulletins.max_danger_ratings(bulletins.main_date())
        self.assertEqual(3, ratings["IT-MeteoMont-01-1"])
        self.assertEqual(3, ratings["IT-MeteoMont-01-1:high"])
        self.assertEqual(2, ratings["IT-MeteoMont-01-1:low"])
        self.assertEqual(1, ratings["IT-MeteoMont-13-3:low"])
        self.assertEqual(0, ratings["IT-MeteoMont-10-1"])

    def test_NO(self):
        processor = avacore.processor_NO.Processor()
        processor.fetch_time_dependant = False
        self._test_processor(processor, "NO-3016")

    def test_PL_12_2026_11_20(self):
        # separate bulletins for Tatry Wysokie and Tatry Zachodnie
        processor = avacore.processor_PL_12.Processor()
        bulletins = self._test_processor(processor, "PL-12")
        self.assertEqual("2026-11-21", bulletins.main_date().isoformat())
        self.assertEqual(
            [["PL-12-01"], ["PL-12-02"]],
            [b.get_region_list() for b in bulletins.bulletins],
        )
        self.assertEqual(
            [
                ("earlier", "considerable", "1700", None),
                ("earlier", "moderate", None, "1700"),
                ("later", "moderate", "1800", None),
                ("later", "low", None, "1800"),
            ],
            [
                (
                    r.validTimePeriod,
                    r.mainValue,
                    r.elevation.lowerBound,
                    r.elevation.upperBound,
                )
                for r in bulletins.bulletins[0].dangerRatings
            ],
        )
        self.assertEqual(
            ["steady", "increasing"],
            [b.tendency[0].tendencyType for b in bulletins.bulletins],
        )

    def test_PL_12_2026_12_07(self):
        # morning/afternoon periods
        processor = avacore.processor_PL_12.Processor()
        bulletins = self._test_processor(processor, "PL-12")
        self.assertEqual("2026-12-08", bulletins.main_date().isoformat())
        [bulletin] = bulletins.bulletins
        self.assertEqual(["PL-12-01", "PL-12-02"], bulletin.get_region_list())
        self.assertEqual(
            ["earlier", "later"],
            [r.validTimePeriod for r in bulletin.dangerRatings],
        )

    def test_PL_12_2026_12_14(self):
        processor = avacore.processor_PL_12.Processor()
        bulletins = self._test_processor(processor, "PL-12")
        self.assertEqual("2026-12-15", bulletins.main_date().isoformat())
        [bulletin] = bulletins.bulletins
        self.assertEqual("PLTOPR263076", bulletin.bulletinID)
        self.assertEqual(
            "2026-12-14T17:21:00+01:00", bulletin.publicationTime.isoformat()
        )
        self.assertEqual(
            "2026-12-15T20:00:00+01:00", bulletin.validTime.endTime.isoformat()
        )

    def test_PL_2026_10_16(self):
        processor = avacore.processor_PL.Processor()
        self._test_processor(processor, "PL")

    def test_SK_2023_11_28(self):
        processor = avacore.processor_caamlv6.Processor2022()
        self._test_processor(processor, "SK")

    def test_SI(self):
        processor = avacore.processor_caamlv6.Processor()
        self._test_processor(processor, "SI")

    def test_SE_2022_12(self):
        processor = avacore.processor_SE.Processor()
        with self.assertRaises(Exception) as context:
            self._test_processor(processor, "SE")
        self.assertRegex(str(context.exception), "'bulletins' is a required property")

    def test_SE(self):
        processor = avacore.processor_SE.Processor()
        self._test_processor(processor, "SE")

    def test_UA_2024_01_17(self):
        processor = avacore.processor_UA.Processor()
        self._test_processor(processor, "UA")

    def test_UA_2024_01_24(self):
        processor = avacore.processor_UA.Processor()
        self._test_processor(processor, "UA")

    def test_UA_2026_12_21(self):
        processor = avacore.processor_UA.Processor()
        self._test_processor(processor, "UA")

    def test_RO_2026_11_24(self):
        processor = avacore.processor_RO.Processor()
        bulletins = self._test_processor(processor, "RO")
        self.assertEqual(
            [(r.mainValue, r.elevation.toString()) for r in bulletins[0].dangerRatings],
            [("moderate", ">1800"), ("low", "<1800")],
        )
        # no problem above 1800 m: no split derivable
        self.assertEqual(
            [(r.mainValue, r.elevation.toString()) for r in bulletins[2].dangerRatings],
            [("low", "")],
        )

    def test_RO_2026_12_21(self):
        processor = avacore.processor_RO.Processor()
        bulletins = self._test_processor(processor, "RO")
        self.assertEqual(
            [(r.mainValue, r.elevation.toString()) for r in bulletins[1].dangerRatings],
            [("moderate", ">1600"), ("low", "<1600")],
        )
