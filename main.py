import pygame
import random
pygame.init()

WIDTH, HEIGHT = 512, 512
clock = pygame.time.Clock()
screen = pygame.display.set_mode((WIDTH, HEIGHT))

tree_rect_width = WIDTH
tree_rect_height = 2*HEIGHT//5
tree_rect_pos = (10, 10)

text = pygame.font.SysFont("arial", 18)

hover_drag_button : bool = False
mouse_on_drag_button : bool = False
mouse_pos = None

class node:
    def __init__(self, item, node_posX, layerNum, pos, width, height):
        self.leftPointer : node = None
        self.rightPointer : node = None
        if layerNum == 0:
            self.posX : int = width//2 + pos[0]
        else:
            self.posX : int = node_posX
        self.layer : int = layerNum
        self.item = item

        self.nodeRadius = 13 # pixels
        self.distLayers = 50 # pixels, vertical distance.
        self.maxLayers = (height - (2*self.nodeRadius + 4)) // self.distLayers # find max vertical dist and divide by dist between layers. Simplify it later to remove maxLayers completely
        self.rootY = ((height - ((self.maxLayers - 1) * self.distLayers))//2 + self.nodeRadius) + pos[1]
        
        self.width = width
        self.height = height
        self.pos = pos

        """
        The position in x of the node is equal to 
        (previous nodes position - k*self.width//(4*(2**(number of current layer-1 [where the layers start index[0]]))). 
        K is -1 when the branch is right and 1 when it is left.

        We first define the root position in X and the layer number. When we create a new node, 
        we set the X pos as self.width//2 and the layer number as 0.

        For each child, we initialise them with the user inputted number, then calculate layer and 
        x position and immediately pass those as arguments.
        """
        

        """
        The position in the y is given by 
        (root Y position + (layer number * distance between layers) - 2 * radius of the nodes). Because nodes only 
        store the layer number, the root Y position is a constant, given by ((height - ((number of layers allowed - 1) * distance 
        between layers))//2 + radius of the nodes). This is because we first find the position 
        of the center of the root node, then add the radius to ensure the root lies doesn't cut the top.
        """

    def insert(self, newNode : int):

        if self.item and self.layer + 1 != self.maxLayers:
            if self.item > newNode:
                if self.leftPointer:
                    self.leftPointer.insert(newNode) # relay the insert instruction to the next layer, no need to calculate anything
                else:
                    self.leftPointer = node(newNode, (self.posX - self.width//(4*(2 ** (self.layer))) ), self.layer + 1, self.pos, self.width, self.height) # have to find the new pos from previous info. k = 1, so pos behind parent in the x.
            elif self.item < newNode:
                if self.rightPointer:
                    self.rightPointer.insert(newNode) # relay the insert instruction to the next layer, no need to calculate anything
                else:
                    self.rightPointer = node(newNode, (self.posX + self.width//(4*(2 ** (self.layer)))), self.layer + 1, self.pos, self.width, self.height) # have to find the new pos from previous info. k = -1, so pos in front of parent in the x.

    def display(self):
        global text

        if self.item:
            if self.leftPointer:
                pygame.draw.line(screen, "#ff7f0e", (self.posX, (self.rootY + (self.layer * self.distLayers) - 2*self.nodeRadius)), (self.leftPointer.posX, (self.rootY + (self.leftPointer.layer * self.distLayers) - 2*self.nodeRadius)), 2)
                self.leftPointer.display()
            pygame.draw.circle(screen, "#ff7f0e", (self.posX, (self.rootY + (self.layer * self.distLayers) - 2*self.nodeRadius)), self.nodeRadius)
            if self.rightPointer:
                pygame.draw.line(screen, "#ff7f0e", (self.posX, (self.rootY + (self.layer * self.distLayers) - 2*self.nodeRadius)), (self.rightPointer.posX, (self.rootY + (self.rightPointer.layer * self.distLayers)) - 2*self.nodeRadius), 2)
                self.rightPointer.display()
            screen.blit(text.render(str(self.item), True, "black"), (self.posX-self.nodeRadius*(2 ** -(1/2)), (self.rootY + (self.layer * self.distLayers) - 2*self.nodeRadius) - self.nodeRadius*(2 ** -(1/2))))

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

root = node(10, None, 0, tree_rect_pos, tree_rect_width, tree_rect_height)
nodes = []

for i in range(40):
    nodes.append(random.randint(1, 30))

while True:
    root = node(10, None, 0, tree_rect_pos, tree_rect_width, tree_rect_height)

    for i in nodes:
        root.insert(i)
    screen.fill("#1E242B")

    tree_space_rect = pygame.rect.Rect(tree_rect_pos[0], tree_rect_pos[1], tree_rect_width, tree_rect_height)
    pygame.draw.rect(screen, "#0F111A", tree_space_rect, border_radius=3)

    mouse_pos = pygame.mouse.get_pos()


    if (tree_rect_pos[0] - 4 <= mouse_pos[0] <= tree_rect_pos[0] + 4) and (tree_rect_pos[1] - 4 <= mouse_pos[1] <= tree_rect_pos[1] + 4):
        mouse_on_drag_button = True
        pygame.draw.rect(screen, "#E6ECF2", pygame.rect.Rect(tree_rect_pos[0]-2, tree_rect_pos[1]-2, 10, 10))
        pygame.draw.rect(screen, "#0F111A", pygame.rect.Rect(tree_rect_pos[0], tree_rect_pos[1], 6, 6))

    for i in pygame.event.get():
        if i.type == pygame.QUIT:
            pygame.quit()

        elif i.type == pygame.MOUSEBUTTONDOWN and mouse_on_drag_button:
            hover_drag_button = True

        elif i.type == pygame.MOUSEBUTTONUP:
            hover_drag_button = False

    if hover_drag_button:
        tree_rect_pos = mouse_pos

    root.display()
    

    pygame.display.update()
    clock.tick(60)