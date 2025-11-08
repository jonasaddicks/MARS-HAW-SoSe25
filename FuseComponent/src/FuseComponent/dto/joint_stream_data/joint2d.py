from dataclasses import dataclass

@dataclass
class Joint2D:
    """
    Represents a 2D joint with position and confidence score.

    Attributes:
        x (float): Horizontal coordinate.
        y (float): Vertical coordinate.
        confidence (float): Confidence level of detection (0.0 to 1.0).
    """
    x: float
    y: float
    confidence: float

    def __str__(self):
        return f'"x":{self.x}, "y":{self.y}, "confidence":{self.confidence}'