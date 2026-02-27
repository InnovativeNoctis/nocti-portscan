"""
Class: ScanResult
Enum: PortStatus
Responsibilities:
    - Store individual port scan results (port, status, banner)
    - Provide methods to format or summarize results
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional

class PortStatus(Enum):
    OPEN = "open"
    CLOSED = "closed"
    FILTERED = "filtered"

@dataclass(slots=True)
class ScanResult:
    port: int
    status: PortStatus
    banner: Optional[str] = None
    
    def __str__(self) -> str:
        parts = [f"Port {self.port}: {self.status.value}"]
        if self.banner:
            parts.append(f"- Banner: {self.banner}")
        return " ".join(parts)
    
    def to_dict(self) -> dict:
        return{
            "port": self.port,
            "status": self.status.value,
            "banner": self.banner
        }
    
    def is_open(self) -> bool:
        return self.status is PortStatus.OPEN