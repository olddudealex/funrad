from .tx_path import PLLChirpBlock, DACIQBlock, AmplifierBlock
from .rx_path import LNABlock, MixerBlock, ADCBlock, IQAmplifierBlock, IFFilterBlock
from .passive import AntennaBlock, CouplerBlock, FilterBlock, AttenuatorBlock, IsolationBlock, WilkinsonDividerBlock
from .target import TargetBlock
from .summing import SumBlock
from .dsp import RangeFFTBlock
from graph.registry import register_block

for _cls in (PLLChirpBlock, DACIQBlock, AmplifierBlock,
             LNABlock, MixerBlock, IQAmplifierBlock, IFFilterBlock, ADCBlock,
             AntennaBlock, CouplerBlock, FilterBlock, AttenuatorBlock, IsolationBlock, WilkinsonDividerBlock,
             TargetBlock, SumBlock, RangeFFTBlock):
    register_block(_cls)

ALL_BLOCKS = [
    PLLChirpBlock, DACIQBlock, AmplifierBlock,
    AntennaBlock, CouplerBlock, FilterBlock, AttenuatorBlock, IsolationBlock, WilkinsonDividerBlock,
    TargetBlock, SumBlock,
    LNABlock, MixerBlock, IQAmplifierBlock, IFFilterBlock, ADCBlock,
    RangeFFTBlock,
]
