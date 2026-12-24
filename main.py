import pygame
import random
import re
import math
pygame.init()

global root

WIDTH, HEIGHT = 1028, 640
clock = pygame.time.Clock()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
transparent_screen = pygame.surface.Surface(((WIDTH, HEIGHT)))
transparent_screen.set_alpha(180)

frame_start_time = 0 # ticks
frame_end_time = 0 # ticks
frame_time = 0 # ticks

lesson_timer = 0
nodes = []
root = None
lesson_name = ""
current_node = root

button_font = pygame.font.SysFont("inter", 18)
text_instruction_font = pygame.font.SysFont("inter", 23)
lesson_title_font = pygame.font.SysFont("inter", 140)
text = ""

mouse_pos = None
drag_button : bool = False
hover_drag_button : bool = False

hover_width_change_button : bool = False
width_change_button : bool = False
hover_height_change_button : bool = False
height_change_button : bool = False

button_tree_boundary_x = 5*WIDTH//7
button_tree_boundary_y = 7*HEIGHT//9

tree_rect_width = 3*WIDTH//5
tree_rect_height = 3*HEIGHT//5
tree_rect_pos = (50, 50)
buttons_rect_pos = (button_tree_boundary_x, 4*HEIGHT//7)

button_height = 40
button_width = 100

"""
X position is simplified from (WIDTH - button_tree_boundary_x)//2 - button_width//2 + button_rect_pos[0].

We also add +- (button_width + space between buttons)//2 when we want two buttons on the same line. Space between buttons is 20 here
This gives ((WIDTH - button_tree_boundary_x - button_width +- (button_width + 20))//2 + buttons_rect_pos[0]), or either
    -> (WIDTH - button_tree_boundary_x + 20)//2 + buttons_rect_pos[0]), for the button with largest x (we added +(button_width + 20))
    -> (WIDTH - button_tree_boundary_x - 2*button_width - 20)//2 + buttons_rect_pos[0]), for the button with lowest x (we added -(button_width + 20))
when simplified.

Y position is given by ((Max Y distance covered by buttons)//(button_height) + (number of button spaces before current button)*(button height + space between buttons) + (local vertical origin)).
Here, that's equal to ((HEIGHT-buttons_rect_pos[1])//(button_height) + k*(button_height + 10) + buttons_rect_pos[1])).
"""

find_button_pos = ((WIDTH - button_tree_boundary_x - button_width)//2 + buttons_rect_pos[0], (HEIGHT-buttons_rect_pos[1])//(button_height) + 3*(button_height + 12) + buttons_rect_pos[1])

random_tree_button_pos = ((WIDTH - button_tree_boundary_x - 2*button_width - 20)//2 + buttons_rect_pos[0], (HEIGHT-buttons_rect_pos[1])//(button_height) + 1*(button_height + 12)+ buttons_rect_pos[1])
insert_button_pos = ((WIDTH - button_tree_boundary_x - 2*button_width - 20)//2 + buttons_rect_pos[0], (HEIGHT-buttons_rect_pos[1])//(button_height)+ 4*(button_height + 12) +buttons_rect_pos[1])

clear_button_pos = ((WIDTH - button_tree_boundary_x + 20)//2 + buttons_rect_pos[0], (HEIGHT-buttons_rect_pos[1])//(button_height)+ 1*(button_height + 12) + buttons_rect_pos[1])
delete_button_pos = ((WIDTH - button_tree_boundary_x + 20)//2 + buttons_rect_pos[0], (HEIGHT-buttons_rect_pos[1])//(button_height) + 4*(button_height + 12) + buttons_rect_pos[1])

text_box_height = 5*(HEIGHT - button_tree_boundary_y)//6
text_box_width = 5*button_tree_boundary_x//6
text_box_pos = (10, (HEIGHT - button_tree_boundary_y - text_box_height)//2 + button_tree_boundary_y)
instruction_text = f"Nothing Here! \nPress any of the binary tree functionalities to start a lesson."
latest_letter_instruction_text = len(instruction_text)
instruction_text_data = ()

keywords = {"false" : "#FF7F0E", "true" : "#26B7FF", "left" : "#FF7F0E", 
            "right" : "#26B7FF", "compare" : "#38D996", "traverse" : "#38D996", 
            "root" : "#38D996", "exists" : "#38D996", "smaller" : "#FF7F0E", "larger" : "#26B7FF"}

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

        self.font_rect_size = 2*self.nodeRadius*math.cos(math.pi/4) # the side length of the square inside which font lies for each node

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

    def display(self, mouse_pos):
        posY = (self.rootY + (self.layer * self.distLayers) - 2*self.nodeRadius)
        distance = (((mouse_pos[0] - self.posX) ** 2) + ((mouse_pos[1] - posY) ** 2)) ** (1/2)

        if self.item:
            if self.leftPointer:
                pygame.draw.line(screen, "#ff7f0e", (self.posX, posY), (self.leftPointer.posX, (self.rootY + (self.leftPointer.layer * self.distLayers) - 2*self.nodeRadius)), 2)
                self.leftPointer.display(mouse_pos)
            
            pygame.draw.circle(screen, "#ff7f0e", (self.posX, posY), self.nodeRadius)

            if self.rightPointer:
                pygame.draw.line(screen, "#ff7f0e", (self.posX, posY), (self.rightPointer.posX, (self.rootY + (self.rightPointer.layer * self.distLayers)) - 2*self.nodeRadius), 2)
                self.rightPointer.display(mouse_pos)

            if distance <= self.nodeRadius: # if the cursor is on the node
                pygame.draw.circle(screen, "#F2E8DC", (self.posX, posY), self.nodeRadius+10, 2)
            if current_node:
                if current_node.item == self.item:
                    pygame.draw.circle(screen, "#F2E8DC", (self.posX, posY), self.nodeRadius+10, 2)
            screen.blit(button_font.render(str(self.item), True, "#0F111A"), (self.posX - button_font.size(str(self.item))[0]//2, posY - button_font.size(str(self.item))[1]//2))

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

def lesson_find(pTarget, pTimer, pLatest_letter, root):
    elapsed = 20000 - pTimer
    text = [f"The target is {pTarget}.", 
            f"To find the targeted item in the tree, \nwe must traverse the tree and compare each element with the target.", 
            f"We first check if the root node exists. \nIf the node exists, we can traverse the tree. \nIf not, we return \'FALSE\', or \'Node Not Found\'.", 
            f"We compare the target to the root node.", 
            f"Here, the root node does not exist. \nWe return \'FALSE\'.", 
            f"If the item is smaller, we traverse to the left.", 
            f"If the item is larger, we traverse to the right.", 
            f"We repeat the process.", 
            f"If the node is the same as the target,\n we return \'TRUE\', or \'Node Found\'"]

    if elapsed < 300:
        return ("", pLatest_letter, pTimer, None)
    elif 550 > elapsed > 300:
        pLatest_letter += 1
        return (text[0], pLatest_letter, pTimer, None)
    elif 1500 > elapsed > 570:
        pLatest_letter += 1
        return (text[1], pLatest_letter, pTimer, None)
    elif 2700 > elapsed > 1520:
        pLatest_letter += 1
        return (text[2], pLatest_letter, pTimer, None)
    elif 3100 > elapsed > 2720:
        pLatest_letter += 1
        if root:
            return (text[3], pLatest_letter, pTimer, root)
        else:
            return (text[4], pLatest_letter, pTimer, None)
    elif root == None and (elapsed) > 3120:
        return ("", 0, 0, current_node)
    elif root and elapsed > 3120:
        if pTarget < current_node.item:
            return (text[5], pLatest_letter, pTimer, current_node.leftPointer)
        elif pTarget > current_node.item:
            return (text[6], pLatest_letter, pTimer, current_node.rightPointer)
        else:
            return(text[7], pLatest_letter, pTimer, current_node)
    else:
        return ("", 0, pTimer, current_node)

def lesson_insert(pTarget, pTimer, pLatest_letter, pRoot):
    global root
    elapsed = 20000 - pTimer
    item_node = node(pTarget, None, 0, tree_rect_pos, tree_rect_width, tree_rect_width)
    text = [f"The item we want to insert is {pTarget}.", 
            f"There is a only one position the item can be at, \nat any given time. To find that position for the tree's \ncurrent state, we must traverse the tree and compare each node with the item.", 
            f"We first check if the root node exists. \nIf the node exists, we can traverse the tree. \nIf not, we insert {pTarget} as the root node.", 
            f"We compare the item to the node.", 
            f"Here, the root node does not exist. \nRoot node is set to {pTarget}.", 
            f"If the item is smaller, we traverse to the left.", 
            f"If the item is larger, we traverse to the right.", 
            f"If the node is the same as the target,\n we stop traversing. There can only be one {pTarget}."
            f"If the current node has no children, we can\n insert {pTarget} at that position."]
    
    if elapsed < 300:
        return ("", pLatest_letter, pTimer, current_node, pRoot)
    elif 550 > elapsed > 300:
        pLatest_letter += 1
        return (text[0], pLatest_letter, pTimer, current_node, pRoot)
    elif 1500 > elapsed > 570:
        pLatest_letter += 1
        return (text[1], pLatest_letter, pTimer, current_node, pRoot)
    elif 2700 > elapsed > 1520:
        pLatest_letter += 1
        return (text[2], pLatest_letter, pTimer, current_node, pRoot)
    elif 3100 > elapsed > 2720:
        pLatest_letter += 1
        if pRoot:
            if (pRoot.item == pTarget):
                return (text[4], 0, 0, current_node, pRoot)
            return (text[3], pLatest_letter, pTimer, pRoot, pRoot)
        else:
            return (text[4], pLatest_letter, pTimer, current_node, item_node)
    elif (not pRoot and (elapsed) > 3120):
        return ("", 0, 0, current_node, pRoot)
    elif pRoot and elapsed > 3120:
        if current_node:
            if pTarget < current_node.item:
                pLatest_letter += 1
                return (text[5], pLatest_letter, pTimer, current_node.leftPointer, pRoot)
            elif pTarget > current_node.item:
                pLatest_letter += 1
                return (text[6], pLatest_letter, pTimer, current_node.rightPointer, pRoot)
            else:
                pLatest_letter += 1
                return(text[7], pLatest_letter, pTimer, current_node, pRoot)
        else:
            pLatest_letter += 1
            return (text[8], pLatest_letter, pTimer, current_node, pRoot)
    else:
        return ("", 0, pTimer, current_node, pRoot)

# ai ------------------------------------------------------------------------
def display_text(text, pos, font, default_color):
    start_x, y = pos
    space_width = font.size(" ")[0]
    line_height = font.get_linesize()

    # 1. Split by \n first so you only pass pos once
    screen.blit(font.render(f"\"", True, default_color), (start_x, y))
    for line in text.split("\n"):
        x = start_x + font.size(f"\"")[0]

        for word in line.split(" "):
            if not word:
                x += space_width
                continue

            # 2. Split into: (leading punct) + (word) + (trailing punct)
            match = re.match(r'^([^\w]*)(.*?)([^\w]*)$', word)
            lead_punct, clean_word, trail_punct = match.groups()

            color = keywords.get(clean_word.lower(), default_color)
            if clean_word.isnumeric():
                color = "#38D996"

            # Render leading punctuation (e.g. opening quote) in default_color
            if lead_punct:
                lead_surf = font.render(lead_punct, True, default_color)
                screen.blit(lead_surf, (x, y))
                x += lead_surf.get_width()

            # Render the keyword itself in its highlight color
            if clean_word:
                word_surf = font.render(clean_word, True, color)
                screen.blit(word_surf, (x, y))
                x += word_surf.get_width()

            # Render trailing punctuation (e.g. .,!?") in default_color
            if trail_punct:
                trail_surf = font.render(trail_punct, True, default_color)
                screen.blit(trail_surf, (x, y))
                x += trail_surf.get_width()


            x += space_width

        # 3. Automatically move down to the next line on every \n
        y += line_height

    screen.blit(font.render(f"\"", True, default_color), (x, y - line_height))
# ai ------------------------------------------------------------------------------

insert_button = button(False, False, insert_button_pos, button_width, button_height)
delete_button = button(False, False, delete_button_pos, button_width, button_height)
find_button = button(False, False, find_button_pos, button_width, button_height)
random_tree_button = button(False, False, random_tree_button_pos, button_width, button_height)
clear_button =  button(False, False, clear_button_pos, button_width, button_height)


while True:
    frame_time = frame_end_time - frame_start_time
    frame_start_time = pygame.time.get_ticks()
    transparent_screen.fill("#93572F")
    if not lesson_timer:
        mouse_pos = pygame.mouse.get_pos()
    else:
        mouse_pos = (0, 0)
    
    screen.fill("#1E242B")

    tree_space_rect = pygame.rect.Rect(tree_rect_pos[0], tree_rect_pos[1], tree_rect_width, tree_rect_height)
    pygame.draw.rect(screen, "#0F111A", tree_space_rect, border_radius=6)

    # button logic
    if (tree_rect_pos[0] - 4 <= mouse_pos[0] <= tree_rect_pos[0] + 4) and (tree_rect_pos[1] - 4 <= mouse_pos[1] <= tree_rect_pos[1] + 4): # drag tree button's rect
        hover_drag_button = True

        if drag_button:
            pygame.draw.rect(screen, "#FF7F0E", pygame.rect.Rect(tree_rect_pos[0]-4, tree_rect_pos[1]-4, 12, 12))
            pygame.draw.rect(screen, "#2D241E", pygame.rect.Rect(tree_rect_pos[0]-2, tree_rect_pos[1]-2, 8, 8))
        else:
            pygame.draw.rect(screen, "#E6ECF2", pygame.rect.Rect(tree_rect_pos[0]-4, tree_rect_pos[1]-4, 12, 12))
            pygame.draw.rect(screen, "#0F111A", pygame.rect.Rect(tree_rect_pos[0]-2, tree_rect_pos[1]-2, 8, 8))

    elif (tree_rect_pos[0] + tree_rect_width - 8 <= mouse_pos[0] <= tree_rect_pos[0] + tree_rect_width + 8) and (tree_rect_pos[1] <= mouse_pos[1] <= tree_rect_pos[1] + tree_rect_height): # drag width button's rect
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

    elif (tree_rect_pos[0] <= mouse_pos[0] <= tree_rect_pos[0] + tree_rect_width) and (tree_rect_pos[1] + tree_rect_height - 8 <= mouse_pos[1] <= tree_rect_pos[1] + tree_rect_height + 8): # drag height button's rect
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
                lesson_timer = 20000
                lesson_name = "INSERT"
                latest_letter_instruction_text = 0
            elif delete_button.hover:
                delete_button.pressed = True
                lesson_timer = 20000
                lesson_name = "DELETE"
                latest_letter_instruction_text = 0
            elif find_button.hover:
                find_button.pressed = True
                lesson_timer = 20000
                lesson_name = "FIND"
                latest_letter_instruction_text = 0
            elif random_tree_button.hover:
                random_tree_button.pressed = True
                if not root:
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

    if pygame.key.get_just_pressed()[pygame.K_ESCAPE]:
        lesson_timer = 0
    elif pygame.key.get_just_pressed()[pygame.K_SPACE]:
        latest_letter_instruction_text = len(instruction_text)
    
    """
    We want to limit the range of size of the screen to be fixed.
    The minimum size is equal to the size of the rect button parallel to the size we are changing.
    For example, if we are reducing the width, then the width if the height control button is the
    min width.

    The tree isn't allowed to exceed a set boundary, in order to leave space for the 
    buttons and font boxes. Hence the max size is equal to the max distance - the position. For example
    the max width is given by (max x distance - initial x pos).
    """

    # tree surface modifications
    if drag_button:
        tree_rect_pos = (min(mouse_pos[0], button_tree_boundary_x - tree_rect_width), min(mouse_pos[1], button_tree_boundary_y - tree_rect_height))
    elif width_change_button:
        tree_rect_width = min(max(mouse_pos[0] - tree_rect_pos[0], 54), button_tree_boundary_x - tree_rect_pos[0]) # width of height change button is 54, so min width is 54.
    elif height_change_button:
        tree_rect_height = min(max(mouse_pos[1] - tree_rect_pos[1], 54), button_tree_boundary_y - tree_rect_pos[1]) # width of height change button is 54, so min width is 54.

    # Drawing and displaying --------------------------------------------------

    # tree
    if root:
        root = node(root.item, None, 0, tree_rect_pos, tree_rect_width, tree_rect_height)
        for i in nodes:
            root.insert(i)
        root.display(mouse_pos)

    # UI
    pygame.draw.rect(screen, "#171C22", pygame.rect.Rect(button_tree_boundary_x, 0, WIDTH - button_tree_boundary_x, HEIGHT))
    pygame.draw.rect(screen, "#171C22", pygame.rect.Rect(0, button_tree_boundary_y, WIDTH, HEIGHT - button_tree_boundary_y))
    pygame.draw.rect(screen, "#0F111A", pygame.rect.Rect(buttons_rect_pos[0]+16, buttons_rect_pos[1], WIDTH - button_tree_boundary_x - 32, 5*(button_height + 10)+20), border_radius=6)
    pygame.draw.line(screen, "#FF7F0E", (0, button_tree_boundary_y), (button_tree_boundary_x, button_tree_boundary_y))
    pygame.draw.line(screen, "#FF7F0E", (button_tree_boundary_x, 0), (button_tree_boundary_x, button_tree_boundary_y))

    pygame.draw.rect(screen, "#526071", pygame.rect.Rect(text_box_pos[0] - 4, text_box_pos[1] - 4, text_box_width + 8, text_box_height + 8))
    pygame.draw.rect(screen, "#2C3540", pygame.rect.Rect(text_box_pos[0], text_box_pos[1], text_box_width, text_box_height), border_radius=6)
    display_text(instruction_text[0:latest_letter_instruction_text], (10 + text_box_pos[0], (10 + text_box_pos[1])), text_instruction_font, "#E6ECF2")

    # insert button
    text = "INSERT"
    if insert_button.pressed:
        insert_button.drawClicked()
        screen.blit(button_font.render(text, True, "#FF7F0E"), (insert_button_pos[0] + (button_width - button_font.size(text)[0])//2, insert_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    elif insert_button.hover:
        insert_button.drawHover()
        screen.blit(button_font.render(text, True, "#E6ECF2"), (insert_button_pos[0] + (button_width - button_font.size(text)[0])//2, insert_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    else:
        insert_button.draw()
        screen.blit(button_font.render(text, True, "#E6ECF2"), (insert_button_pos[0] + (button_width - button_font.size(text)[0])//2, insert_button_pos[1]+(button_height - button_font.size(text)[1])//2))

    # delete button
    text = "DELETE"
    if delete_button.pressed:
        delete_button.drawClicked()
        screen.blit(button_font.render(text, True, "#FF7F0E"), (delete_button_pos[0] + (button_width - button_font.size(text)[0])//2, delete_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    elif delete_button.hover:
        delete_button.drawHover()
        screen.blit(button_font.render(text, True, "#E6ECF2"), (delete_button_pos[0] + (button_width - button_font.size(text)[0])//2, delete_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    else:
        delete_button.draw()
        screen.blit(button_font.render(text, True, "#E6ECF2"), (delete_button_pos[0] + (button_width - button_font.size(text)[0])//2, delete_button_pos[1]+(button_height - button_font.size(text)[1])//2))

    # find button
    text = "FIND"
    if find_button.pressed:
        find_button.drawClicked()
        screen.blit(button_font.render(text, True, "#FF7F0E"), (find_button_pos[0] + (button_width - button_font.size(text)[0])//2, find_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    elif find_button.hover:
        find_button.drawHover()
        screen.blit(button_font.render(text, True, "#E6ECF2"), (find_button_pos[0] + (button_width - button_font.size(text)[0])//2, find_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    else:
        find_button.draw()
        screen.blit(button_font.render(text, True, "#E6ECF2"), (find_button_pos[0] + (button_width - button_font.size(text)[0])//2, find_button_pos[1]+(button_height - button_font.size(text)[1])//2))
   
    # random button
    text = "RANDOM"
    if random_tree_button.pressed:
        random_tree_button.drawClicked()
        screen.blit(button_font.render(text, True, "#FF7F0E"), (random_tree_button_pos[0] + (button_width - button_font.size(text)[0])//2, random_tree_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    elif random_tree_button.hover:
        random_tree_button.drawHover()
        screen.blit(button_font.render(text, True, "#E6ECF2"), (random_tree_button_pos[0] + (button_width - button_font.size(text)[0])//2, random_tree_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    else:
        random_tree_button.draw()
        screen.blit(button_font.render(text, True, "#E6ECF2"), (random_tree_button_pos[0] + (button_width - button_font.size(text)[0])//2, random_tree_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    
    # clear button
    text = "CLEAR"
    if clear_button.pressed:
        clear_button.drawClicked()
        screen.blit(button_font.render(text, True, "#FF7F0E"), (clear_button_pos[0] + (button_width - button_font.size(text)[0])//2, clear_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    elif clear_button.hover:
        clear_button.drawHover()
        screen.blit(button_font.render(text, True, "#E6ECF2"), (clear_button_pos[0] + (button_width - button_font.size(text)[0])//2, clear_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    else:
        clear_button.draw()
        screen.blit(button_font.render(text, True, "#E6ECF2"), (clear_button_pos[0] + (button_width - button_font.size(text)[0])//2, clear_button_pos[1]+(button_height - button_font.size(text)[1])//2))
    
    screen.blit(button_font.render("UTILITIES", True, "#F2E8DC"), ((WIDTH - button_tree_boundary_x - button_font.size("UTILITIES")[0])//2 + buttons_rect_pos[0], (button_height - button_font.size("U")[1])//2 + (HEIGHT-buttons_rect_pos[1])//(button_height) + buttons_rect_pos[1])) # here, the variable used to center the rect is the width of the word in px, not button_width.
    screen.blit(button_font.render("BINARY TREE FUNCTIONALITIES", True, "#F2E8DC"), ((WIDTH - button_tree_boundary_x - button_font.size("BINARY TREE FUNCTIONALITIES")[0])//2 + buttons_rect_pos[0], (button_height - button_font.size("B")[1])//2 + (HEIGHT-buttons_rect_pos[1])//(button_height) + 2*(button_height + 12) + buttons_rect_pos[1])) # We also use the font height to center the word vertically

    # instructions and lessons
    if 20000 - lesson_timer < 300:
        screen.blit(transparent_screen, (0,0))
        screen.blit(lesson_title_font.render(lesson_name, True, "#FF7F0E"), ((WIDTH - lesson_title_font.size(lesson_name)[0])//2, (HEIGHT - lesson_title_font.size(lesson_name)[1])//2))
        screen.blit(button_font.render("Lesson:", True, "#FF7F0E"), ((WIDTH - button_font.size(lesson_name)[0])//2, (HEIGHT - lesson_title_font.size(lesson_name)[1])//2 - (button_font.size("Lesson")[1] + 20)))

    if lesson_timer > 0:
        lesson_timer -= (frame_time)
    else:
        lesson_timer = 0
        lesson_name = ""
        instruction_text = f"Nothing Here! \nPress any of the binary tree functionalities to start a lesson."
    
    if lesson_name == "FIND":
        instruction_text_data = lesson_find(20, lesson_timer, latest_letter_instruction_text, root)
        instruction_text = instruction_text_data[0]  # the text to display
        latest_letter_instruction_text = instruction_text_data[1]  # the current last letter of the text
        lesson_timer = instruction_text_data[2]  # the timer, so it can be reset at will
        current_node = instruction_text_data[3]  # the current node in order to display the current node being traversed
        root = instruction_text_data[4]  # the current node in order to display the current node being traversed
    elif lesson_name == "INSERT":
        instruction_text_data = lesson_insert(20, lesson_timer, latest_letter_instruction_text, root)
        instruction_text = instruction_text_data[0]  # the text to display
        latest_letter_instruction_text = instruction_text_data[1]  # the current last letter of the text
        lesson_timer = instruction_text_data[2]  # the timer, so it can be reset at will
        current_node = instruction_text_data[3]  # the current node in order to display the current node being traversed
        root = instruction_text_data[4]  # the current node in order to display the current node being traversed
    print(root)

    frame_end_time = pygame.time.get_ticks()
    print(lesson_timer)
    pygame.display.update()
    clock.tick(60)


#palette
"#26B7FF"
"#38D996"
"#FF7F0E"
"#93572F"
"#2D241E"
"#0F111A"
"#171C22"
"#1E242B"
"#E6ECF2"
"#F2E8DC"