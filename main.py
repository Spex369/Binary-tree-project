import pygame
import random
pygame.init()

WIDTH, HEIGHT = 1028, 640
clock = pygame.time.Clock()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
nodes = []
root = None

tree_rect_width = 3*WIDTH//5
tree_rect_height = 3*HEIGHT//5
tree_rect_pos = (10, 10)

text = pygame.font.SysFont("arial", 18)

mouse_pos = None
drag_button : bool = False
hover_drag_button : bool = False


hover_width_change_button : bool = False
width_change_button : bool = False
hover_height_change_button : bool = False
height_change_button : bool = False

button_tree_boundary_x = 5*WIDTH//7
button_tree_boundary_y = 7*HEIGHT//9

button_height = 40
button_width = 100

clear_button_pos = ((WIDTH + button_tree_boundary_x - button_width)//2, button_tree_boundary_y//(button_height)+button_height)
random_tree_button_pos = ((WIDTH + button_tree_boundary_x - 2*button_width)//2 - 10, button_tree_boundary_y//(button_height)+10+2*button_height) # x position is simplified from (WIDTH - button_tree_boundary_x)//2 - button_width//2 + button_tree_boundary_x. We then subtract or add (width+20)//2. (20 is the chosen distance between the 2)
find_button_pos = ((WIDTH + button_tree_boundary_x)//2 + 10, button_tree_boundary_y//(button_height)+10+2*button_height)
insert_button_pos = ((WIDTH + button_tree_boundary_x - 2*button_width)//2 - 10, button_tree_boundary_y//(button_height)+90+3*button_height)
delete_button_pos = ((WIDTH + button_tree_boundary_x)//2 + 10, button_tree_boundary_y//(button_height)+90+3*button_height)

class button:
    def __init__(self, hover : bool, pressed : bool, pos : tuple, width : int, height : int):
        self.pressed = pressed
        self.pos : tuple = pos
        self.hover = hover
        self.width = width
        self.height = height
        self.borderSize = 4

    def draw(self):
        pygame.draw.rect(screen, "#2C3540", pygame.rect.Rect(self.pos[0], self.pos[1], self.width, self.height))

    def drawHover(self):
        pygame.draw.rect(screen, "#526071", pygame.rect.Rect(self.pos[0] - self.borderSize, self.pos[1] - self.borderSize, self.width + 2*self.borderSize, self.height + 2*self.borderSize), border_radius=6)
        pygame.draw.rect(screen, "#2C3540", pygame.rect.Rect(self.pos[0], self.pos[1], self.width, self.height))

    def drawClicked(self):
        pygame.draw.rect(screen, "#FF7F0E", pygame.rect.Rect(self.pos[0] - self.borderSize, self.pos[1] - self.borderSize, self.width + 2*self.borderSize, self.height + 2*self.borderSize), border_radius=6)
        pygame.draw.rect(screen, "#2D241E", pygame.rect.Rect(self.pos[0], self.pos[1], self.width, self.height))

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
        self.distLayers = 80 # pixels, vertical distance.
        self.maxLayers = max((height - (2*self.nodeRadius + 4)) // self.distLayers, 1) # find max vertical dist and divide by dist between layers. Simplify it later to remove maxLayers completely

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

insert_button = button(False, False, insert_button_pos, button_width, button_height)
delete_button = button(False, False, delete_button_pos, button_width, button_height)
find_button = button(False, False, find_button_pos, button_width, button_height)
random_tree_button = button(False, False, random_tree_button_pos, button_width, button_height)
clear_button =  button(False, False, clear_button_pos, button_width, button_height)


while True:
    mouse_pos = pygame.mouse.get_pos()
    
    screen.fill("#1E242B")

    tree_space_rect = pygame.rect.Rect(tree_rect_pos[0], tree_rect_pos[1], tree_rect_width, tree_rect_height)
    pygame.draw.rect(screen, "#0F111A", tree_space_rect, border_radius=6)

    # button logic
    if (tree_rect_pos[0] - 4 <= mouse_pos[0] <= tree_rect_pos[0] + 4) and (tree_rect_pos[1] - 4 <= mouse_pos[1] <= tree_rect_pos[1] + 4): # drag tree button's rect
        hover_drag_button = True

        if drag_button:
            pygame.draw.rect(screen, "#FF7F0E", pygame.rect.Rect(tree_rect_pos[0]-2, tree_rect_pos[1]-2, 10, 10))
            pygame.draw.rect(screen, "#2D241E", pygame.rect.Rect(tree_rect_pos[0], tree_rect_pos[1], 6, 6))
        else:
            pygame.draw.rect(screen, "#E6ECF2", pygame.rect.Rect(tree_rect_pos[0]-2, tree_rect_pos[1]-2, 10, 10))
            pygame.draw.rect(screen, "#0F111A", pygame.rect.Rect(tree_rect_pos[0], tree_rect_pos[1], 6, 6))

    elif (tree_rect_pos[0] + tree_rect_width - 4 <= mouse_pos[0] <= tree_rect_pos[0] + tree_rect_width + 4) and (tree_rect_pos[1] <= mouse_pos[1] <= tree_rect_pos[1] + tree_rect_height): # drag width button's rect
        hover_width_change_button = True

        if width_change_button:
            pygame.draw.rect(screen, "#FF7F0E", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width - 7, tree_rect_pos[1] + tree_rect_height//2 - 50//2 - 2, 14, 54)) # height of rect is 54 px. Width is 14 px.
            pygame.draw.rect(screen, "#2D241E", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width - 5, tree_rect_pos[1] + tree_rect_height//2 - 50//2, 10, 50))
            
            for i in range(4):
                pygame.draw.rect(screen, "#FF7F0E", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width - 3, tree_rect_pos[1] + tree_rect_height//2 - 50//2 + 10 * (i+1), 6, 2))
        else:
            pygame.draw.rect(screen, "#E6ECF2", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width - 7, tree_rect_pos[1] + tree_rect_height//2 - 50//2 - 2, 14, 54)) # height of rect is 54 px. Width is 14 px.
            pygame.draw.rect(screen, "#0F111A", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width - 5, tree_rect_pos[1] + tree_rect_height//2 - 50//2, 10, 50))

            for i in range(4):
                pygame.draw.rect(screen, "#E6ECF2", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width - 3, tree_rect_pos[1] + tree_rect_height//2 - 50//2 + 10 * (i+1), 6, 2))

    elif (tree_rect_pos[0] <= mouse_pos[0] <= tree_rect_pos[0] + tree_rect_width) and (tree_rect_pos[1] + tree_rect_height - 4 <= mouse_pos[1] <= tree_rect_pos[1] + tree_rect_height + 4): # drag height button's rect
        hover_height_change_button = True

        if height_change_button:
            pygame.draw.rect(screen, "#FF7F0E", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width//2 - 50//2 - 2, tree_rect_pos[1] + tree_rect_height - 7, 54, 14)) # height of rect is 54 px. Width is 14 px.
            pygame.draw.rect(screen, "#2D241E", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width//2 - 50//2, tree_rect_pos[1] + tree_rect_height - 5, 50, 10))
            
            for i in range(4):
                pygame.draw.rect(screen, "#FF7F0E", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width//2 - 50//2 + 10 * (i+1), tree_rect_pos[1] + tree_rect_height - 3, 2, 6))
        else:
            pygame.draw.rect(screen, "#E6ECF2", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width//2 - 50//2 - 2, tree_rect_pos[1] + tree_rect_height - 7, 54, 14)) # height of rect is 54 px. Width is 14 px.
            pygame.draw.rect(screen, "#0F111A", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width//2 - 50//2, tree_rect_pos[1] + tree_rect_height - 5, 50, 10))
            
            for i in range(4):
                pygame.draw.rect(screen, "#E6ECF2", pygame.rect.Rect(tree_rect_pos[0] + tree_rect_width//2 - 50//2 + 10 * (i+1), tree_rect_pos[1] + tree_rect_height - 3, 2, 6))
            
    elif (insert_button_pos[0] <= mouse_pos[0] <= insert_button_pos[0] + button_width) and (insert_button_pos[1] <= mouse_pos[1] <= insert_button_pos[1] + button_height): # insert button's rect
        insert_button.hover = True
    
    elif (delete_button_pos[0] <= mouse_pos[0] <= delete_button_pos[0] + button_width) and (delete_button_pos[1] <= mouse_pos[1] <= delete_button_pos[1] + button_height): # delete button's rect
        delete_button.hover = True

    elif (find_button_pos[0] <= mouse_pos[0] <= find_button_pos[0] + button_width) and (find_button_pos[1] <= mouse_pos[1] <= find_button_pos[1] + button_height): # find button's rect
        find_button.hover = True

    elif (random_tree_button_pos[0] <= mouse_pos[0] <= random_tree_button_pos[0] + button_width) and (random_tree_button_pos[1] <= mouse_pos[1] <= random_tree_button_pos[1] + button_height): # random tree generation button's rect
        random_tree_button.hover = True

    elif (clear_button_pos[0] <= mouse_pos[0] <= clear_button_pos[0] + button_width) and (clear_button_pos[1] <= mouse_pos[1] <= clear_button_pos[1] + button_height):
        clear_button.hover = True
    
    else:
        hover_drag_button = False
        hover_width_change_button = False
        hover_height_change_button = False
        insert_button.hover = False
        delete_button.hover = False
        find_button.hover = False
        random_tree_button.hover = False
        clear_button.hover = False

    # event conditions
    for i in pygame.event.get():
        if i.type == pygame.QUIT:
            pygame.quit()

        elif i.type == pygame.MOUSEBUTTONDOWN:
            if hover_drag_button:
                drag_button = True
            elif hover_width_change_button:
                width_change_button = True
            elif hover_height_change_button:
                height_change_button = True
            elif insert_button.hover:
                insert_button.pressed = True
            elif delete_button.hover:
                delete_button.pressed = True
            elif find_button.hover:
                find_button.pressed = True
            elif random_tree_button.hover:
                random_tree_button.pressed = True

                root = node(random.randint(20, 40), None, 0, tree_rect_pos, tree_rect_width, tree_rect_height)
                nodes = []
                for i in range(random.randint(3, 30)):
                    nodes.append(random.randint(1, 60))

            elif clear_button.hover:
                clear_button.pressed = True
                nodes = []

        elif i.type == pygame.MOUSEBUTTONUP:
            drag_button = False
            width_change_button = False
            height_change_button = False
            insert_button.pressed = False
            delete_button.pressed = False
            find_button.pressed = False
            random_tree_button.pressed = False
            clear_button.pressed = False

    """
    We want to limit the range of size of the screen to be fixed.
    The minimum size is equal to the size of the rect button parallel to the size we are changing.
    For example, if we are reducing the width, then the width if the height control button is the
    min width.

    The tree isn't allowed to exceed a set boundary, in order to leave space for the 
    buttons and text boxes. Hence the max size is equal to the max distance - the position. For example
    the max width is given by (max x distance - initial x pos).
    """

    # tree surface modifications
    if drag_button:
        tree_rect_pos = (min(mouse_pos[0], button_tree_boundary_x - tree_rect_width), min(mouse_pos[1], button_tree_boundary_y - tree_rect_height))
    elif width_change_button:
        tree_rect_width = min(max(mouse_pos[0] - tree_rect_pos[0], 54), button_tree_boundary_x - tree_rect_pos[0]) # width of height change button is 54, so min width is 54.
    elif height_change_button:
        tree_rect_height = min(max(mouse_pos[1] - tree_rect_pos[1], 54), button_tree_boundary_y - tree_rect_pos[1]) # width of height change button is 54, so min width is 54.

    # tree
    if root:
        root = node(root.item, None, 0, tree_rect_pos, tree_rect_width, tree_rect_height)
        for i in nodes:
            root.insert(i)
        root.display()

    # UI
    pygame.draw.rect(screen, "#171C22", pygame.rect.Rect(button_tree_boundary_x, 0, WIDTH - button_tree_boundary_x, HEIGHT))
    pygame.draw.rect(screen, "#171C22", pygame.rect.Rect(0, button_tree_boundary_y, WIDTH, HEIGHT - button_tree_boundary_y))
    pygame.draw.line(screen, "#FF7F0E", (0, button_tree_boundary_y), (button_tree_boundary_x, button_tree_boundary_y))
    pygame.draw.line(screen, "#FF7F0E", (button_tree_boundary_x, 0), (button_tree_boundary_x, button_tree_boundary_y))

    # insert button
    if insert_button.pressed:
        insert_button.drawClicked()
        screen.blit(text.render("INSERT", True, "#FF7F0E"), (insert_button_pos[0]+17, insert_button_pos[1]+(button_height - text.get_height())//2))
    elif insert_button.hover:
        insert_button.drawHover()
        screen.blit(text.render("INSERT", True, "#E6ECF2"), (insert_button_pos[0]+17, insert_button_pos[1]+(button_height - text.get_height())//2))
    else:
        insert_button.draw()
        screen.blit(text.render("INSERT", True, "#E6ECF2"), (insert_button_pos[0]+17, insert_button_pos[1]+(button_height - text.get_height())//2))

    # delete button
    if delete_button.pressed:
        delete_button.drawClicked()
        screen.blit(text.render("DELETE", True, "#FF7F0E"), (delete_button_pos[0]+13, delete_button_pos[1]+(button_height - text.get_height())//2))
    elif delete_button.hover:
        delete_button.drawHover()
        screen.blit(text.render("DELETE", True, "#E6ECF2"), (delete_button_pos[0]+13, delete_button_pos[1]+(button_height - text.get_height())//2))
    else:
        delete_button.draw()
        screen.blit(text.render("DELETE", True, "#E6ECF2"), (delete_button_pos[0]+13, delete_button_pos[1]+(button_height - text.get_height())//2))

    # find button
    if find_button.pressed:
        find_button.drawClicked()
        screen.blit(text.render("FIND", True, "#FF7F0E"), (find_button_pos[0]+27, find_button_pos[1]+(button_height - text.get_height())//2))
    elif find_button.hover:
        find_button.drawHover()
        screen.blit(text.render("FIND", True, "#E6ECF2"), (find_button_pos[0]+27, find_button_pos[1]+(button_height - text.get_height())//2))
    else:
        find_button.draw()
        screen.blit(text.render("FIND", True, "#E6ECF2"), (find_button_pos[0]+27, find_button_pos[1]+(button_height - text.get_height())//2))
   
    # random button
    if random_tree_button.pressed:
        random_tree_button.drawClicked()
        screen.blit(text.render("RANDOM", True, "#FF7F0E"), (random_tree_button_pos[0]+11, random_tree_button_pos[1]+(button_height - text.get_height())//2))
    elif random_tree_button.hover:
        random_tree_button.drawHover()
        screen.blit(text.render("RANDOM", True, "#E6ECF2"), (random_tree_button_pos[0]+11, random_tree_button_pos[1]+(button_height - text.get_height())//2))
    else:
        random_tree_button.draw()
        screen.blit(text.render("RANDOM", True, "#E6ECF2"), (random_tree_button_pos[0]+11, random_tree_button_pos[1]+(button_height - text.get_height())//2))
    
    # cleqr button
    if clear_button.pressed:
        clear_button.drawClicked()
        screen.blit(text.render("CLEAR", True, "#FF7F0E"), (clear_button_pos[0]+17, clear_button_pos[1]+(button_height - text.get_height())//2))
    elif clear_button.hover:
        clear_button.drawHover()
        screen.blit(text.render("CLEAR", True, "#E6ECF2"), (clear_button_pos[0]+17, clear_button_pos[1]+(button_height - text.get_height())//2))
    else:
        clear_button.draw()
        screen.blit(text.render("CLEAR", True, "#E6ECF2"), (clear_button_pos[0]+17, clear_button_pos[1]+(button_height - text.get_height())//2))
    
    screen.blit(text.render("BINARY TREE FUNCTIONALITIES", True, "#F2E8DC"), ((WIDTH + button_tree_boundary_x - 2*button_width)//2 - 40, (button_tree_boundary_y//(button_height)+3*button_height+50)))
    screen.blit(text.render("UTILITIES", True, "#F2E8DC"), ((WIDTH + button_tree_boundary_x - button_width)//2 + 6, (button_tree_boundary_y//(button_height)+5)))
    pygame.display.update()
    clock.tick(60)


#palette
"#FF7F0E"
"#2D241E"
"#0F111A"
"#171C22"
"#1E242B"
"#E6ECF2"