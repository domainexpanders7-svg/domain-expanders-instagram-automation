from abc import ABC, abstractmethod
from typing import Dict, Any
from src.common.utils import setup_logger

class BaseModule(ABC):
    """Abstract Base Class for all automation pipeline modules."""
    def __init__(self, module_name: str):
        self.name = module_name
        self.logger = setup_logger(f"IAC-Engine.Modules.{module_name}")
        self.logger.info(f"Successfully initialized module: {module_name}")

    @abstractmethod
    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the module's core task.
        
        Args:
            payload: A dictionary carrying inputs and states from preceding components.
            
        Returns:
            A dictionary carrying outputs and updated execution states.
        """
        pass
