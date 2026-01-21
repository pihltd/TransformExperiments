import argparse
import sys
import bento_mdf
from crdclib import crdclib
sys.path.append('../bento-transforms/src')
sys.path.append('../bento-transforms/tests/samples')
from bento_transforms.converters.converter import Converter
from bento_transforms.mdf import TransformReader


def main(args):
    configs = crdclib.readYAML(args)

    #The Neccessary:
    fromMDF = bento_mdf.MDF(*configs['lift_from_model_files'])
    toMDF = bento_mdf.MDF(*configs['lift_to_model_files'])
    tmdf = TransformReader(configs['mappingfile'], handle='tmdf')
    loadsheets = configs['sourcefiles']

    # move load sheets into a dictionary of dataframes



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", "--configfile", required=True,  help="Configuration file containing all the input info")
    parser.add_argument("-v", "--verbose", help="Verbose Output")

    args = parser.parse_args()

    main(args)