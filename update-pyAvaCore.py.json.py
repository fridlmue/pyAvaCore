from urllib.request import urlretrieve

urlretrieve(
    "https://gitlab.com/eaws/eaws-regions/-/raw/master/public/outline_properties/index.json",
    "avacore/pyAvaCore.py.json",
)
