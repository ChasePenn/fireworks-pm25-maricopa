"""Cut the national EPA AirData hourly zips down to Maricopa County.
Usage: python extract.py FOLDER_WITH_ZIPS"""
import sys, glob, os
import pandas as pd

SRC = sys.argv[1]
COLS = ["State Code","County Code","Site Num","Parameter Code","POC","Latitude","Longitude",
        "Date Local","Time Local","Sample Measurement","Method Code"]
os.makedirs("data", exist_ok=True)
for name, kind, code in [("pm25","88101",88101), ("pm10","81102",81102), ("wind","WIND",61103)]:
    parts = []
    for path in sorted(glob.glob(f"{SRC}/hourly_{kind}_*.zip")):
        for c in pd.read_csv(path, usecols=COLS, chunksize=500_000,
                             dtype={"State Code": str, "County Code": str}):
            c = c[(c["State Code"].str.zfill(2) == "04") & (c["County Code"].str.zfill(3) == "013")
                  & (c["Parameter Code"] == code)]
            if code == 88101:                      # EPA method-code advisory
                c = c[~c["Method Code"].isin([236, 238])]
            parts.append(c)
        print(path, flush=True)
    d = pd.concat(parts).drop(columns=["State Code","County Code","Method Code"])
    d.to_csv(f"data/{name}.csv.gz", index=False)
    print(name, len(d))
