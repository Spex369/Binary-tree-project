import pygame
import random
pygame.init()

WIDTH, HEIGHT = 512, 512
clock = pygame.time.Clock()
screen = pygame.display.set_mode((WIDTH, HEIGHT))

text = pygame.font.SysFont("arial", 18)

class node:
    def __init__(self, item, posx, layerNum):
        global HEIGHT
        self.leftPointer : node = None
        self.rightPointer : node = None
        self.posX : int = posx
        self.layer : int = layerNum
        self.item = item
        self.maxLayers = 5
        self.distLayers = 100 # pixels, vertical distance.
        self.nodeRadius = 13 # pixels
        self.rootY = ((HEIGHT - ((self.maxLayers - 1) * self.distLayers))//2 + self.nodeRadius)

        """
        The position in x of the node is equal to 
        (previous nodes position - k*WIDTH//(4*(2**(number of current layer-1 [where the layers start index[0]]))). 
        K is -1 when the branch is right and 1 when it is left.

        We first define the root position in X and the layer number. When we create a new node, 
        we set the X pos as WIDTH//2 and the layer number as 0.

        For each child, we initialise them with the user inputted number, then calculate layer and 
        x position and immediately pass those as arguments.
        """
        

        """
        The position in the y is given by 
        (root Y position + (layer number * distance between layers)). Because nodes only 
        store the layer number, the root Y position is a constant, given by ((HEIGHT - ((number of layers allowed - 1) * distance 
        between layers))//2 + radius of the nodes). This is because we first find the position 
        of the center of the root node, then add the radius to ensure the root lies doesn't cut the top.
        """

    def insert(self, newNode : int):
        global WIDTH

        if self.item and self.layer != self.maxLayers:
            if self.item > newNode:
                if self.leftPointer:
                    self.leftPointer.insert(newNode) # relay the insert instruction to the next layer, no need to calculate anything
                else:
                    self.leftPointer = node(newNode, (self.posX - WIDTH//(4*(2 ** (self.layer))) ), self.layer + 1) # have to find the new pos from previous info. k = 1, so pos behind parent in the x.
            elif self.item < newNode:
                if self.rightPointer:
                    self.rightPointer.insert(newNode) # relay the insert instruction to the next layer, no need to calculate anything
                else:
                    self.rightPointer = node(newNode, (self.posX + WIDTH//(4*(2 ** (self.layer)))), self.layer + 1) # have to find the new pos from previous info. k = -1, so pos in front of parent in the x.

    def display(self):
        global text

        if self.item:
            if self.leftPointer:
                self.leftPointer.display()
            pygame.draw.circle(screen, "#ff7f0e", (self.posX, (self.rootY + (self.layer * self.distLayers))), self.nodeRadius)
            screen.blit(text.render(str(self.item), True, "black"), (self.posX-self.nodeRadius*(2 ** -(1/2)), (self.rootY + (self.layer * self.distLayers)) - self.nodeRadius*(2 ** -(1/2))))
            if self.rightPointer:
                self.rightPointer.display()

    def remove(self, target):
        current = self
        while current.item != target.item and current.item != None:
            previous = current
            if target.item > current.item:
                current = current.rightPointer
            elif target.item < current.item:
                current = current.leftPointer

        if (current.leftPointer == None) and (current.rightPointer == None): # both
            smallest = self.findMin(current.rightPointer) # finding the value of the sallest node in the right branch (right, left, left, left, ...)
            current.item = smallest.item
            smallest = None
            
        elif (current.leftPointer == None) ^ (current.rightPointer == None): # only one (^ == xor operation)
            if previous.item > current.item: # checking if the child is in the left branch
                previous.leftPointer = None
            elif previous.item < current.item: # checking if the child is in the right branch
                previous.rightPointer = None
        elif not (current.leftPointer and current.rightPointer):
            if previous.item > current.item: # checking if the child is in the left branch
                previous.leftPointer = None
            elif previous.item < current.item: # checking if the child is in the right branch
                previous.rightPointer = None

    def findMin(self, pNode):
        if pNode.right != None:
            return self.findMin(pNode.right)
        return pNode.right

root = node(10, WIDTH//2, 0)
for i in range(20):
    root.insert(random.randint(1, 30))
while True:
    screen.fill("black")

    for i in pygame.event.get():
        if i.type == pygame.QUIT:
            pygame.quit()

    root.display()
    

    pygame.display.update()
    clock.tick(60)