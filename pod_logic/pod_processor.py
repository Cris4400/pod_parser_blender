import inspect
from .utils.utils import *
from .utils.blocks import *

class PodProcessor:
    # Recibe un map con todos los datos leidos
    def __init__(self):
        self.options_map = {}
        
    def process_pod_data(self, pod_map):
        result = {}
        
        for key in pod_map:
            result_tuple = identifiers.get(key, None)
            
            if not result_tuple:
                continue
            
            block_name     = result_tuple[0]
            block_function = result_tuple[1]
            include_block  = result_tuple[2]
            
            pod_map_value = pod_map[key]
            if block_function:
                processed_block = (
                    block_function(self.options_map, pod_map_value)
                    if len(inspect.getfullargspec(block_function).args) > 1
                    else block_function(pod_map_value)
                )
        
                # None and 0 gets same result
                if include_block:
                    result[block_name] = processed_block
                continue
                
            result[block_name] = []
            for map in pod_map_value:
                result[block_name].append(self.process_pod_data(map))
                
        return result
    