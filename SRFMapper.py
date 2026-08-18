import pandas as pd
import bento_mdf
from thefuzz import process
from thefuzz import fuzz

srfxlfile = '/media/sf_VMShare/SRF/CRDC_Submission_Request_Template_v3.5_04082026.xlsx'

#xlthing = pd.ExcelFile(srfxlfile)

#print(xlthing.sheet_names)

srfsheets = ['PI and Contact', 'Program and Study', 'Data Access and Disease', 'Data Types' ]

srfheaders = {}
for srfsheet in srfsheets:
    df = pd.read_excel(srfxlfile, sheet_name=srfsheet)
    srfheaders[srfsheet] = df.columns.tolist()

mdffiles = ['https://raw.githubusercontent.com/CBIIT/cds-model/refs/heads/11.0.3/model-desc/cds-model.yml', 'https://raw.githubusercontent.com/CBIIT/cds-model/refs/heads/11.0.3/model-desc/cds-model-props.yml']

mdf = bento_mdf.MDF(*mdffiles)

mdfprops = []

for mdfprop in mdf.model.props.keys():
    mdfprops.append(mdfprop[1])

#print(mdfprops)

# https://typesense.org/learn/fuzzy-string-matching-python/
matchlist = []
for sheet, headers in srfheaders.items():
    for header in headers:
        #match_ratios = thefuzz.process.extract(header, mdfprops, scorer=thefuzz.fuzz.token_sort_ratio)
        bestmatch = process.extractOne(header, mdfprops, scorer=fuzz.token_sort_ratio)
        matchlist.append({"srf_field": header, f"{mdf.handle}_field": bestmatch[0], "score": bestmatch[1]})
match_df = pd.DataFrame(matchlist)

filename = f"SRF_to_{mdf.handle}_{mdf.version}_field_mapping.tsv"

match_df.to_csv(f"/home/pihl/{filename}", sep="\t", index=False)
            