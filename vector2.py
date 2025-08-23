"""
Two Vector2 must be equal if their x and y components are both equal

__eq__: 
    evalates whether 2 objects are the same using this condition
__hash__: 
    makes sure all Vector2 with the same x and y components map to the same value in a Dict 
add: 
    adds the 2 Vector2 passed as arguments
direction: 
    calculates the direction vector from "fromPos" to "toPos"
manhattenDistance: 
    calculates the manhatten distance from "fromPos" to "toPos"
relativeQuadrants: 
    calculates which quadrants "pos" lies in, using "origin" as the origin. 
    "pos" can lie in multiple quadrants simultaneously
    quadrants[i] = 1 if "pos" lies in the quadrant, 0 if it doesn't.
"""

class Vector2:
    def __init__(self, x: int | float, y: int | float) -> None:
        self.x = x
        self.y = y
    

    def __eq__(self, value: any) -> bool:
        if isinstance(value, Vector2):
            return self.x == value.x and self.y == value.y
        return False
        
    
    def __hash__(self) -> hash:
        return hash((self.x, self.y))
    

    @staticmethod
    def add(vec0: "Vector2", vec1: "Vector2") -> "Vector2":
        return Vector2(vec0.x + vec1.x, vec0.y + vec1.y)


    @staticmethod
    def direction(fromPos: "Vector2", toPos: "Vector2") -> "Vector2":
        return Vector2(toPos.x - fromPos.x, toPos.y - fromPos.y)


    @staticmethod
    def manhattenDistance(fromPos: "Vector2", toPos: "Vector2") -> int | float:
        return abs(toPos.x - fromPos.x) + abs(toPos.y - fromPos.y)
    
    
    @staticmethod
    def relativeQuadrants(origin: "Vector2", pos: "Vector2") -> tuple[int]:
        diffVector = Vector2.direction(fromPos=origin, toPos=pos)
        quadrants = [0, 0, 0, 0]
        if diffVector.x >= 0 and diffVector.y >= 0:
            quadrants[0] = 1
        if diffVector.x <= 0 and diffVector.y >= 0:
            quadrants[1] = 1
        if diffVector.x <= 0 and diffVector.y <= 0:
            quadrants[2] = 1
        if diffVector.x >= 0 and diffVector.y <= 0:
            quadrants[3] = 1
        return tuple(quadrants)


