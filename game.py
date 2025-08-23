"""
getKeyVector:
    returns the move vector associated with the key currently being pressed
    returns None if there is no key currently pressed

Board.setupSnake:
    initializes the snakeHead to the middle of the board and the snakeBody to the coordinate below
Board.setupApples:
    initializes the apples in random grass positions
Board.randomGrassPos:
    generates a random position Vector2 representing a grass position on the board
Board.display:
    generates the board as text and prints it in the CLI
Board.entityAtPos:
    gets the entity at the position on the board supplied
    entity can be either ["snake", "apple", "wall", "grass"]
Board.updateSnake:
    if the snake collided with grass, it updates the head and removes the tail position
    if it collided with an apple, it updates the head only, making the snake longer
Board.removeApple:
    removes the apple the snakeHead collided with
Board.addApple:
    generates a new apple in a random grass position
Board.immediateDangerToSnake:
    returns whether the left, right, top, bottom tiles around the snakeHead are dangerous
    tiles are dangerous if they are walls or snakeBody
Board.nearestAppleToSnake:
    returns the position of the apple nearest to the snakeHead
Board.manhattenSnakeToNearestApple:
    returns the manhatten distance between the snakeHead and the nearest apple

SnakeGame.neuralNetworkLoop:
    contains the game loop for a neural network, so that it can evaluate the loaded chromosome's fitness
SnakeGame.playerLoop:
    contains the game loop for a player
"""


from time import sleep
from random import randint
from termcolor import colored
from vector2 import Vector2
from network import Network
import keyboard, os


# number of times the snake moves per second
MOVE_PER_SEC_PLAYER = 5
MOVE_PER_SEC_NETWORK = 50 # when watching the network in the CLI, not while the chromosomes are evolving

# maximum moves the network can make before stopping (prevent circular movement)
NETWORK_MAX_MOVES = 500

# defining the fitness rewarded for each action
FITNESS_EXPLORE = 5
FITNESS_MOVE_TO_APPLE = 3
FITNESS_MOVE = 1
FITNESS_EAT_APPLE = 200
FITNESS_DEATH = -2000
FITNESS_WIN = 100000

# number of times the game checks whether the player is pressing a key per second
KEY_CHECKS_PER_SEC = 1000

# number of apples on the board at the start of the game
STARTING_APPLES = 3

# dimensions of the board (not including the walls)
BOARD_DIMS = Vector2(9, 9)

# maps a key to a Vector2, used for movement of the snake
MAP_KEY_TO_VECTOR2 = {
    "w": Vector2(0, -1),
    "a": Vector2(-1, 0),
    "s": Vector2(0, 1),
    "d": Vector2(1, 0),
}

# maps an entity to the coloured text used for displaying in the CLI
MAP_ENTITY_TO_TEXT = {
    "wall": colored(text="  ", on_color="on_black"),
    "snakeHead": colored(text="  ", on_color="on_blue"),
    "snakeBody": colored(text="  ", on_color="on_light_blue"),
    "apple": colored(text="  ", on_color="on_red"),
    "grass": colored(text="  ", on_color="on_green"),
}

# maps a directional Vector2 to a onehot tuple | 1 = direction | [left, right, up, down]
MAP_VECTOR2_TO_ONEHOT = {
    Vector2(-1, 0): (1,0,0,0), 
    Vector2(1, 0): (0,1,0,0),
    Vector2(0, -1): (0,0,1,0),
    Vector2(0, 1): (0,0,0,1),
}

# maps a onehot tuple to a directional Vector2 | 1 = direction | [left, right, up, down]
MAP_ONEHOT_TO_VECTOR2 = {
    (1,0,0,0): Vector2(-1, 0),
    (0,1,0,0): Vector2(1, 0),
    (0,0,1,0): Vector2(0, -1),
    (0,0,0,1): Vector2(0, 1),
}



def getKeyVector() -> Vector2 | None:
    keyVector = None
    for key, vector in MAP_KEY_TO_VECTOR2.items():
        if keyboard.is_pressed(key):
            keyVector = vector
            break
    return keyVector



class Board:
    def __init__(self):
        self.setupSnake()
        self.setupApples()


    def setupSnake(self) -> None:
        snakeHeadStart = Vector2(BOARD_DIMS.x//2, BOARD_DIMS.y//2)
        snakeBodyStart = Vector2(BOARD_DIMS.x//2, BOARD_DIMS.y//2 + 1)
        self.snake = [snakeHeadStart, snakeBodyStart]


    def setupApples(self) -> None:
        self.apples = []
        for _ in range(STARTING_APPLES):
            self.apples.append(self.randomGrassPos())


    def randomGrassPos(self) -> Vector2:
        if len(self.snake) == BOARD_DIMS.x * BOARD_DIMS.y:
            raise Exception("No grass positions exist: the snake fills the board")
        while True:
            x, y = randint(0, BOARD_DIMS.x-1), randint(0, BOARD_DIMS.y-1)
            pos = Vector2(x, y)
            if pos not in self.snake and pos not in self.apples:
                return pos
    

    def display(self) -> None:
        os.system("cls")
        display = MAP_ENTITY_TO_TEXT["wall"] * (BOARD_DIMS.x + 2) + "\n"
        for y in range(BOARD_DIMS.y):
            row = MAP_ENTITY_TO_TEXT["wall"]
            for x in range(BOARD_DIMS.x):
                pos = Vector2(x, y)
                entity = "grass"
                if pos == self.snake[0]: entity = "snakeHead"
                elif pos in self.snake: entity = "snakeBody"
                elif pos in self.apples: entity = "apple"
                row += MAP_ENTITY_TO_TEXT[entity]
            row += MAP_ENTITY_TO_TEXT["wall"] + "\n"
            display += row
        display += MAP_ENTITY_TO_TEXT["wall"] * (BOARD_DIMS.x + 2)
        print(display)


    def entityAtPos(self, pos: Vector2) -> str:
        entity = "grass"
        if pos in self.snake: entity = "snake"
        elif pos in self.apples: entity = "apple"
        elif any(coord < 0 or coord >= dim for coord, dim in ((pos.x, BOARD_DIMS.x), (pos.y, BOARD_DIMS.y))): entity = "wall"
        return entity


    def updateSnake(self, newSnakeHead: Vector2, collisionEntity: str) -> None:
        self.snake.insert(0, newSnakeHead)
        if collisionEntity == "grass":
            self.snake.pop(-1)


    def removeApple(self, newSnakeHead: Vector2) -> None: # removes the apple where the snake head is moving to
        try:
            self.apples.remove(newSnakeHead)
        except ValueError:
            print(f"Attempted to remove an apple - there is no apple at the snakeHead")


    def addApple(self) -> None:
        self.apples.append(self.randomGrassPos())


    def immediateDangerToSnake(self) -> tuple[int]:
        snakeHead = self.snake[0]
        leftPos = Vector2(snakeHead.x-1, snakeHead.y)
        rightPos = Vector2(snakeHead.x+1, snakeHead.y)
        topPos = Vector2(snakeHead.x, snakeHead.y-1)
        bottomPos = Vector2(snakeHead.x, snakeHead.y+1)
        leftDanger = leftPos.x < 0 or leftPos in self.snake
        rightDanger = rightPos.x >= BOARD_DIMS.x or rightPos in self.snake
        topDanger = topPos.y < 0 or topPos in self.snake
        bottomDanger = bottomPos.y >= BOARD_DIMS.y or bottomPos in self.snake
        return (int(leftDanger), int(rightDanger), int(topDanger), int(bottomDanger))


    def nearestAppleToSnake(self) -> Vector2:
        near = BOARD_DIMS.x + BOARD_DIMS.y + 1 # bigger than maximum manhatten distance
        nearApple = None
        for apple in self.apples:
            dist = Vector2.manhattenDistance(fromPos=self.snake[0], toPos=apple)
            if dist < near:
                near = dist
                nearApple = apple
        return nearApple


    def manhattenSnakeToNearestApple(self) -> int | float:
        nearestApple = self.nearestAppleToSnake()
        return Vector2.manhattenDistance(fromPos=self.snake[0], toPos=nearestApple)



class SnakeGame:
    @staticmethod
    def neuralNetworkLoop(network: Network, displayingBoard: bool) -> float:
        board = Board()
        fitness = 0
        explored = set()
        moving = MAP_KEY_TO_VECTOR2["w"]
        prevNearAppleDist = board.manhattenSnakeToNearestApple()

        for _ in range(NETWORK_MAX_MOVES):
            immediateDanger = board.immediateDangerToSnake()

            nearApple = board.nearestAppleToSnake()
            nearAppleDist = board.manhattenSnakeToNearestApple()
            nearAppleQuadrants = Vector2.relativeQuadrants(origin=board.snake[0], pos=nearApple)

            if nearAppleDist < prevNearAppleDist:
                fitness += FITNESS_MOVE_TO_APPLE
            prevNearAppleDist = nearAppleDist

            movingOnehot = MAP_VECTOR2_TO_ONEHOT[moving]

            inputs = immediateDanger + nearAppleQuadrants + movingOnehot
            outputs = network.forward(inputs=inputs)
            moving = MAP_ONEHOT_TO_VECTOR2[outputs]

            newSnakeHead = Vector2.add(vec0=board.snake[0], vec1=moving)
            collisionEntity = board.entityAtPos(pos=newSnakeHead)

            if collisionEntity in ["wall", "snake"]:
                fitness -= 100 
                break

            board.updateSnake(newSnakeHead=newSnakeHead, collisionEntity=collisionEntity)
            explored.add(newSnakeHead)

            if len(board.snake) == BOARD_DIMS.x * BOARD_DIMS.y:
                    fitness += FITNESS_WIN 
                    break
            elif collisionEntity == "grass":
                fitness += FITNESS_MOVE 
            elif collisionEntity == "apple":
                fitness += FITNESS_EAT_APPLE 
                board.removeApple(newSnakeHead=newSnakeHead)
                board.addApple()

            if displayingBoard: 
                sleep(1/MOVE_PER_SEC_NETWORK)
                board.display()

        fitness += len(explored) * FITNESS_EXPLORE
        return fitness


    @staticmethod
    def playerLoop() -> None:
        board = Board()
        board.display()
        keyboard.wait("w")
        moving = MAP_KEY_TO_VECTOR2["w"]
        keyChecksSinceMove = 0

        while True:
            sleep(1/KEY_CHECKS_PER_SEC)

            keyVector = getKeyVector()
            keyChecksSinceMove += 1
            moving = keyVector if keyVector else moving

            if keyChecksSinceMove < KEY_CHECKS_PER_SEC / MOVE_PER_SEC_PLAYER:
                continue

            keyChecksSinceMove = 0

            newSnakeHead = Vector2.add(board.snake[0], moving)
            collisionEntity = board.entityAtPos(pos=newSnakeHead)

            if collisionEntity in ["wall", "snake"]:
                break
        
            board.updateSnake(newSnakeHead=newSnakeHead, collisionEntity=collisionEntity)

            if collisionEntity == "apple":
                board.removeApple(newSnakeHead=newSnakeHead)
                board.addApple()
                
            board.display()



if __name__ == "__main__":
    SnakeGame.playerLoop()