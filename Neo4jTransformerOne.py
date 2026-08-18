import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)
import bento_mdf
import pandas as pd
import argparse
import os
from crdclib import crdclib
import sys
sys.path.insert(1,'../CRDCTransformationLibrary/src')
import mdfTools
import Neo4JConnection as njc
import cypherQueryBuilders as cqb
sys.path.insert(1,'../bento-transforms/src')
from bento_transforms.converters.converter import Converter
from bento_transforms.mdf import TransformReader



def modelAndVersionCheck(fromMDF, toMDF, inputs, outputs):
    isgood = True
    #To check
    if fromMDF.handle != inputs['Model']:
        print(f"Input model MISMACTH: {fromMDF.handle} and {inputs['Model']}")
        isgood = False
    if fromMDF.version != inputs['Version']:
        print(f"Input version MISMACTH: {fromMDF.handle}:{fromMDF.version} and {inputs['Model']}:{inputs['Version']}")
        isgood = False
    if toMDF.handle != outputs['Model']:
        print(f"Output model MISMACTH: {toMDF.handle} and {outputs['Model']}")
        isgood = False
    if toMDF.version != outputs['Version']:
        print(f"Output version MISMATCH: {toMDF.handle}:{toMDF.version} and {outputs['Model']}{outputs['Version']}")
        isgood = False
    return isgood



def readLoadSheets(sheetlist):
    final = {}
    for entry in sheetlist:
        for node, csvfile in entry.items():
            final[node] = pd.read_csv(csvfile)
    return final


def fromNodeLister(df):
    nodelist = []
    rawmaterial = df['source'].unique().tolist()
    for entry in rawmaterial:
        splitlist = entry.split('.')
        nodelist.append(splitlist[0])
    return nodelist



def singleMappedNodeMove(srcnodelist, dbnodelist, conn, to_df):
    # Used when there is 1 source node moving to 1 destination node
    srcnode = srcnodelist[0]
    if srcnode.upper() in dbnodelist:
        query = cqb.cypherGetBasicNodeQuery(srcnodelist[0])
        results = conn.query(query=query)
        datalist = []
        for entry in results:
            #print(entry.data()[srcnode])
            datalist.append(entry.data()[srcnode])
            # This is not done, it's just storing the returned data in the df, it's not moving any data
        temp_df = pd.DataFrame(datalist)
        to_df = pd.merge(to_df, temp_df)
    return to_df


def multiMappedNodeMove(srcnodelist, dbnodelist, conn, fromMDF, to_df):
    #Get edges assocaited with each node in the list
    for srcnode in srcnodelist:
        srcedges = fromMDF.model.edges_by_src(fromMDF.model.nodes[srcnode])
        for srcedge in srcedges:
         print(f"Source node: {srcnode} has Dst node {srcedge.dst.handle} and Src node {srcedge.src.handle} and Name: {srcedge.handle}")

         #MATCH (s:SAMPLE)-[r:OF_SAMPLE]-(d:PARTICIPANT) RETURN s,d



def weWantToMoveIt(to_df, to_node, to_proplist, tmdf, identities_df, conn, dbnodelist, fromMDF, verbose=0):
    #srcmodelname = tmdf.mdf['TransformDefinitions']['Defaults']['Inputs']['Model']
    #srcmodelversion = tmdf.mdf['TransformDefinitions']['Defaults']['Inputs']['Version']
    node_df = pd.DataFrame(columns=['source', 'dest'])
    for to_prop in to_proplist:
        queryterm = f"{to_node}.{to_prop}"
        match_df = identities_df.query('dest == @queryterm')
        if len(match_df) == 1:
            node_df = pd.concat([node_df, match_df])
    srcnodelist = fromNodeLister(node_df)
    srcnodelist = list(set(srcnodelist))
    if verbose >= 2:
        print(f"To Node: {to_node}\tFrom Nodes: {srcnodelist}")
    # If there is only one srcnode, go straight to building a query.  If multiple, need to get edges.
    if len(srcnodelist) == 1:
        to_df = singleMappedNodeMove(srcnodelist, dbnodelist, conn, to_df)
    elif len(srcnodelist) > 1:
        to_df = multiMappedNodeMove(srcnodelist, dbnodelist, conn, fromMDF, to_df)
    return to_df




def main(args):
    verbose = args.verbose
    if verbose >= 1:
        print(f"Reading config file {args.configfile}")
    configs = crdclib.readYAML(args.configfile)

    #The Neccessary Setup:
    if verbose >= 1: 
        print("Creating from MDF model")
    fromMDF = bento_mdf.MDF(*configs['lift_from_model_files'])
    if verbose >= 2:
        print(f"From Model {fromMDF.handle} Version {fromMDF.version}")
    if verbose >= 1: 
        print("Creating to MDF model")
    toMDF = bento_mdf.MDF(*configs['lift_to_model_files'])
    if verbose >= 2:
        print(f"To Model {toMDF.handle} Version {toMDF.version}")
    if verbose >= 1: 
        print("Creating transformation object")
    tmdf = TransformReader(configs['mappingFile'], handle='tmdf')
    inputs = tmdf.mdf['TransformDefinitions']['Defaults']['Inputs']
    outputs = tmdf.mdf['TransformDefinitions']['Defaults']['Outputs']
    if verbose >= 2:
        print(f"Mapping input Model: {inputs['Model']}\tVersion: {inputs['Version']}")
        print(f"Mapping output Model: {outputs['Model']}\tVersion: {outputs['Version']}")
    isgood = modelAndVersionCheck(fromMDF, toMDF, inputs, outputs)
    if isgood:
        print("Inputs and outputs match, proceeding")
    else:
        print("Input and output mismatch, stopping program")
        sys.exit(0)
    
    if verbose >= 1:
        print("Establishing db connection")
    conn = njc.Neo4jConnection(os.getenv('NEO4J_URI'), os.getenv('NEO4J_USERNAME'),os.getenv('NEO4J_PASSWORD'))
    if verbose >= 1:
        print("Getting the database node list")
        #MOVE THIS SO IT ONLYRUNS ONCE
    dbnodelist = cqb.cypherUniqueLabels(conn, fromMDF.handle, fromMDF.version)

    # Create a dataframe of identities
    identities_df = pd.DataFrame(tmdf.mdf['TransformDefinitions']['Identities'], columns=['source', 'dest'])

    # Setup up the destination load sheeting in a dictionary of dataframes
    if verbose >= 1:
        print(f"Building load sheets for {toMDF.handle} Version {toMDF.version}")
    to_loadsheets = crdclib.mdfBuildLoadSheets(toMDF)

    # Get the starting loadsheets
    if verbose >= 1:
        print("Reading starting load files")
    from_loadsheets = readLoadSheets(configs['sourcefiles'])

    #print(identities_df)

    #Start the move
    for to_node, to_df in to_loadsheets.items():
        to_proplist = to_df.columns.tolist()
        if verbose >= 1:
            print(f"Starting transform for destination node: {to_node}")
        if verbose >=2:
            print(f"Columns: {to_proplist}")
        to_df = weWantToMoveIt(to_df, to_node, to_proplist, tmdf, identities_df, conn, dbnodelist, fromMDF, verbose=verbose)
        if verbose >= 3:
            print(to_df)
        
        


   



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", "--configfile", required=True,  help="Configuration file containing all the input info")
    parser.add_argument('-v', '--verbose', action='count', default=0, help=("Verbosity: -v main section -vv subroutine messages -vvv data returned shown"))

    args = parser.parse_args()

    main(args)