# pyAvaCore

Python library to download and parse [EAWS](https://www.avalanches.org/) avalanche bulletins.
PyAvaCore can generate [CAAMLv6](https://gitlab.com/albina-euregio/albina-caaml/-/tree/master/6.0) (CAAMLv6 is not yet officially released) compliant JSON files for the supported regions and Avalanche Warning Services (AWS).

## License

This Project is Licensed under GPL-3.0

## Utilization

pyAvaCore is used in the [ALBINA](https://gitlab.com/albina-euregio) project to parse the neighbor bulletins in a unified way as JSON-File and a ratings.json file with the danger levels for the regions. This is used to augment the map with the danger rating information.

* https://avalanche.report/

pyAvaCore is used by [EAWS](https://www.avalanches.org/) to visualize (almost all) avalanche bulletins of Europe on a single map:

* https://www.avalanches.org/

It is also used as parser for the mobile app ["avaRisk"](https://github.com/fridlmue/harbour-avarisk) as background parser to fetch a wide variety of reports.

## Dependencies

As on some target platforms the number of available Python dependencies is limited, the project aims to work with minimal external dependencies. The dependencies can be found in the ["pyproject.toml"](pyproject.toml). Python 3.9 is the current Python target version. On Windows, please install the package `tzdata`.

## Contributing

Install [uv](https://docs.astral.sh/uv/). Run `uv sync`.

## CLI Parameters

```
> python -m avacore --help
usage: avacore [-h] [--lang LANG] [--date DATE] [--regions REGIONS]
               [--merge-dates DATES] [--merge-regions REGIONS]
               [--protect-overwrite-now TIMESTAMP] [--output OUTPUT]
               [--geojson GEOJSON] [--cli CLI]

Download and parse EAWS avalanche bulletins

options:
  -h, --help            show this help message and exit
  --lang LANG           language to fetch avalanche bulletins for
  --date DATE           date to fetch avalanche bulletins for;
                        date is specified in ISO 8601 format `YYYY-MM-DD`;
                        multiple dates may be specified using a space separator;
                        an ISO 8601 interval may be specified as `YYYY-MM-DD/YYYY-MM-DD`
  --regions REGIONS     avalanche regions to download
  --merge-dates DATES   dates to merge into one file
  --merge-regions REGIONS
                        avalanche regions to merge into one file
  --protect-overwrite-now TIMESTAMP
                        exclude bulletins prior the given timestamp
  --output OUTPUT       output directory
  --log LOG             directory for log files
  --geojson GEOJSON     eaws-regions directory containing *micro-regions_elevation.geojson.json of
  --cli CLI             print output to cli? [y]es, [n]o or [o]nly to cli ([o] will not write files)
```

In default configuration, pyAvaCore will fetch the bulletins for all supported regions. 

The regions to fetch can be limited with the `--regions` parameter. Multiple regions can be entered delimited by space. E. g. `python -m avacore --regions AT-02 IT-57` will fetch the bulletins for AT-02 and IT-57 only.

The files are written to `./data` by default the folder can be adjusted by setting the `--output ./subfolder/of/choice`.
The log files are written to `./logs` by default the folder can be adjusted by setting the `--log ./subfolder/of/choice`.

A CLI output of the bulletin can be generated with the `--cli` parameter. Default is `n`, which gives no CLI output. With `y` a CLI output is generated in addition to the JSON files. With `o`, only the cli output is generated but no JSON files are written.

## Supported Regions

At the moment, the following regions are supported. The languages refer to the bulletin texts; "ratings only" and "ratings and problems only" denote regions without bulletin texts.

| Region ID | Region | Avalanche warning service | Languages |
| --- | --- | --- | --- |
| AD | Andorra | [SMA](https://www.meteo.ad/en/snowstate) | ratings only |
| AT-02 | Austria: Kärnten | [LWD Kärnten](https://lawinenwarndienst.ktn.gv.at) | EN/CA/DE/ES/FR/IT/OC/SL |
| AT-03 | Austria: Niederösterreich | [LWD Niederösterreich](https://www.lawinenwarndienst-niederoesterreich.at) | EN/DE |
| AT-04 | Austria: Oberösterreich | [LWD Oberösterreich](https://oberoesterreich.avalanche-warnings.eu) | EN/DE |
| AT-05 | Austria: Salzburg | [LWD Salzburg](https://lawine.salzburg.at/en) | EN/DE |
| AT-06 | Austria: Steiermark | [LWD Steiermark](https://www.lawine-steiermark.at) | EN/DE/IT |
| AT-07 | Austria: Tirol | [LWD Tirol](https://avalanche.report) | EN/CA/DE/ES/FR/IT/OC/SL |
| AT-08 | Austria: Vorarlberg | [LWD Vorarlberg](https://warnung.vorarlberg.at/vtgdb/dist/index.html#//lwd_lagebericht_en.html) | EN/DE |
| CH | Switzerland (including Liechtenstein) | [SLF](https://whiterisk.ch/en/conditions) | EN/DE/FR/IT |
| CZ | Czechia | [HS ČR](https://www.horskasluzba.cz/cz/pocasi-na-horach/lavinova-predpoved) | CS |
| DE-BY | Germany: Bayern | [LWD Bayern](https://lawinenwarndienst.bayern.de/) | EN/DE |
| ES | Spain: AEMET regions | [AEMET](https://www.aemet.es/es/eltiempo/prediccion/montana/boletin_peligro_aludes) | ES |
| ES-AR | Spain: Aragón | [Aludes Aragón](https://aludes.aragon.es/) | EN/CA/DE/ES/FR/IT/OC |
| ES-CT | Spain: Catalunya | [ICGC](https://bpa.icgc.cat) | EN/CA/ES |
| ES-CT-L | Spain: Val d'Aran | [Centre de Lauegi d'Aran](https://lauegi.report/en) | EN/CA/DE/ES/FR/IT/OC |
| FI | Finland | [FMI](https://en.ilmatieteenlaitos.fi/avalanche-forecast) | ratings only |
| FR | France | [Météo-France](https://meteofrance.com/meteo-montagne) | FR |
| GB | Great Britain: Scotland | [SAIS](https://www.sais.gov.uk) | EN |
| IS | Iceland | [IMO](https://en.vedur.is/avalanches/forecast/) | EN/IS |
| IT-21 | Italy: Piemonte | [AINEVA](https://bollettini-en.aineva.it) | EN/DE/FR/IT |
| IT-23 | Italy: Valle d'Aosta | [AINEVA](https://bollettini-en.aineva.it) | EN/DE/FR/IT |
| IT-25 | Italy: Lombardia | [AINEVA](https://bollettini-en.aineva.it) | EN/DE/FR/IT |
| IT-25-SO-LI | Italy: Livigno | [ALPSOLUT](https://www.livigno.eu/en/avalanche-bulletin) | ratings and problems only |
| IT-32-BZ | Italy: Südtirol/Alto Adige | [AINEVA](https://avalanche.report) | EN/CA/DE/ES/FR/IT/OC/SL |
| IT-32-TN | Italy: Trentino | [AINEVA](https://avalanche.report) | EN/CA/DE/ES/FR/IT/OC/SL |
| IT-34 | Italy: Veneto | [AINEVA](https://bollettini-en.aineva.it) | EN/DE/FR/IT |
| IT-36 | Italy: Friuli Venezia Giulia | [AINEVA](https://bollettini-en.aineva.it) | EN/DE/FR/IT |
| IT-57 | Italy: Marche | [AINEVA](https://bollettini-en.aineva.it) | EN/DE/FR/IT |
| IT-MeteoMont | Italy: MeteoMont regions | [METEOMONT Carabinieri](https://meteomont.carabinieri.it/home?lang=en) | ratings and problems only |
| NO | Norway | [NVE](https://www.varsom.no/en/avalanches/avalanche-warnings/) | EN/NO |
| PL | Poland (excluding Tatra) | [Górskie OPR](https://lawiny.gopr.pl/) | EN/PL |
| PL-12 | Poland: Tatra | [Tatrzańskie OPR](https://lawiny.topr.pl/en/home-english/) | EN/PL |
| RO | Romania | [ANM](https://www.meteoromania.ro/Upload-Produse/nivologie/nivologie.pdf) | RO |
| SE | Sweden | [Naturvårdsverket](https://lavinprognoser.se/en/) | SV |
| SI | Slovenia | [ARSO](https://meteo.arso.gov.si/met/en/weather/bulletin/mountain/avalanche/bulletin/) | EN/DE/IT/SL |
| SK | Slovakia | [SLP+HZS](https://avalanches.sk/) | EN/SK |
| UA | Ukraine | [Ukrainian Hydrometeorological Center](https://www.meteo.gov.ua/en/Sniholavinni-poperedzhennya) | ratings and problems only |

### RegionIDs

Region IDs follow the [EAWS regions](https://gitlab.com/eaws/eaws-regions) (names: [micro-regions_names/en.json](https://gitlab.com/eaws/eaws-regions/-/blob/master/public/micro-regions_names/en.json), map: https://regions.avalanches.org/).

## Credits

The parser uses the png.py file from the [PyPNG-Project](https://github.com/drj11/pypng) ([MIT License](https://github.com/drj11/pypng/blob/main/LICENCE)).
