#Converts a CCDI style csv mapping file into a Bento transformation file
import pandas as pd
import argparse
from crdclib import crdclib

def csv2df(csvfile):
    csv_df = pd.read_csv(csvfile, sep="\t")
    return csv_df

def thingCounter(thinglist):
    if len(thinglist) != 1:
        return None
    else:
        return thinglist[0]

def getModelStuff(csv_df):

    fhandlelist = csv_df.lift_from_model.unique().tolist()
    fhandle = thingCounter(fhandlelist)
    thandlelist = csv_df.lift_to_model.unique().tolist()
    thandle = thingCounter(thandlelist)
    fversionlist = csv_df.lift_from_version.unique().tolist()
    fversion = thingCounter(fversionlist)
    tversionlist = csv_df.lift_to_version.unique().tolist()
    tversion = thingCounter(tversionlist)
    return {'fversion':fversion, 'fhandle':fhandle, 'tversion':tversion, 'thandle':thandle}

def identitiesList(csv_df):
    idlist = []
    for index, row in csv_df.iterrows():
        if row.mapping_type == 'CDE':
            idlist.append([f"{row.lift_from_node}.{row.lift_from_prop}", f"{row.lift_to_node}.{row.lift_to_prop}"])
    return idlist

def buildDict(csv_df, modelinfo):
    finalyml = {}
    # Constants
    finalyml['Nodes'] = None
    finalyml['Relationships'] = None
    #Trnasform defs
    inputs = {'Model': modelinfo['fhandle'], 'Version': modelinfo['fversion'], 'Node': None}
    outputs = {'Model': modelinfo['thandle'], 'Version': modelinfo['tversion'], 'Node': None}
    package = {'Name': 'bento-transforms', 'Version': '0.1.0'}
    identities = identitiesList(csv_df)
    finalyml['TransformDefinitions'] = {'Defaults':{'Inputs':inputs, 'Outputs': outputs, 'Package': package}, 'Identities':identities}

    return finalyml


def main (args):
    configs = crdclib.readYAML(args.configfile)
    csv_df = csv2df(configs['csvfile'])
    modelinfo = getModelStuff(csv_df)

    finaldict = buildDict(csv_df=csv_df, modelinfo=modelinfo)

    crdclib.writeYAML(configs['ymlfile'], finaldict)



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", "--configfile", required=True,  help="Configuration file containing all the input info")
    parser.add_argument('-v', '--verbose', action='count', default=0, help=("Verbosity: -v main section -vv subroutine messages -vvv data returned shown"))

    args = parser.parse_args()

    main(args)