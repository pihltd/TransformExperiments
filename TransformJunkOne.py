import sys
sys.path.append('../bento-transforms/src')
from bento_transforms.converters.converter import Converter
from bento_transforms.mdf import TransformReader

mappingfile = '/media/sf_VMShare/ModelMapping/CCDI_v3.1.0-CDS_v10.0.0.yml'

tmdf = TransformReader(mappingfile, handle='tmdf')


