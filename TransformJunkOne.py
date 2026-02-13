import sys
import pprint
from types import SimpleNamespace
sys.path.append('../bento-transforms/src')
sys.path.append('../bento-transforms/tests/samples')
from bento_transforms.converters.converter import Converter
from bento_transforms.mdf import TransformReader
from bento_transforms.graph.meta import TransformModel

class dotdict(dict):
    # Dot notation for dictionaries
    __getattr__ = dict.get
    __setattr__ = dict.__setitem__
    __delattr__ = dict.__delitem__

mappingfile = '/media/sf_VMShare/ModelMapping/DeDup_CCDI_v3.1.0-CDS_v10.0.0.yml'
#mappingfile = '/media/sf_VMShare/ModelMapping/CCDI_v3.1.0-CDS_v10.0.0.yml'




tmdf = TransformReader(mappingfile, handle='tmdf', mdf_schema='/home/pihl/github/bento-transforms/tests/samples/mdf-schema-tf.yaml')
print(f"TMDF:\n{tmdf}\tis of type:\t{type(tmdf)}")
print(f"tmdf.mdf is of type {type(tmdf.mdf)}")
print(tmdf.mdf['TransformDefinitions'].keys())  # Highest level keys from the transformation.  Nodes, Relationships, TransformDefinitions

#tmdl = TransformModel()
#print(f"tmdl type: {type(tmdl)}")
#tmdfdot = dotdict(tmdf.mdf)
tmdfdot = SimpleNamespace(**tmdf.mdf)
transforms = SimpleNamespace(**tmdf.mdf['TransformDefinitions'])
#print(tmdf.mdf['TransformDefintions'].keys())
#pprint.pprint(transforms)
pprint.pprint(f"Defaults:\n{transforms.Defaults}")
pprint.pprint(f"Transforms:\n{transforms.Transforms}")
pprint.pprint(f"Identities:\n{transforms.Identities}")
#print(tmdfdot.TransformDefinitions)
#print(tmdfdot.TransformDefinitions.keys())
#pprint.pprint(tmdfdot.TransformDefinitions.Identities)
#pprint.pprint(tmdf.mdf['TransformDefinitions']['Identities'])

#print(tmdf.files) # Mapping file used to create the object
#print(tmdf.mdf) #The whole mapping enchilada
#print(tmdf.mdf['TransformDefinitions']) #The transformations
#print(#tmdf.mdf['TransformDefinitions']['Defaults']['Inputs']) #Input model info
#print(tmdf.mdf['TransformDefinitions']['Defaults']['Outputs']) #Output model info
#print(tmdf.mdf.input_defaults())
#print(vars(tmdf))

#pprint.pprint(vars(tmdf))


