import gymnasium as gym
import numpy as np
from enum import Enum
import random
import pygame
import sys
from os import path
#Code tường minh, dễ đọc: Bạn có thể gọi lệnh kiểu như: if action == RobotAction.LEFT: thay vì if action == 0:
class RobotAction(Enum):
    LEFT = 0
    DOWN = 1
    RIGHT = 2
    UP = 3

class GridTile(Enum):
    _FLOOR = 0
    ROBOT = 1
    TARGET = 2
    OBSTACLE = 3
    #self.name: Sẽ lấy ra tên của phần tử đó dưới dạng chữ (ví dụ: "_FLOOR", "ROBOT", "TARGET").
    # Vi du: Ở ô Floor nos sẽ trả về _ (là kí tự đầu)
    def __str__(self): 
        return self.name[:1]

class WarehouseRobot:
    def __init__(self,grid_rows,grid_cols,obstacles,fps = 1):
        self.grid_rows = grid_rows
        self.grid_cols = grid_cols
        self.obstacles = obstacles
        self.reset() # De goi tu ben ngoai
        self.fps = fps
        self.last_action=''
        self._init_pygame()
    def reset(self,seed = None):
        self.robot_pos = [0,0]

        random.seed(seed)
        self.target_pos = [random.randint(1,self.grid_rows - 1), random.randint(1,self.grid_cols - 1)]
    # robot_action:RobotAction la bien robot_action voi kieu du lieu RobotAction va -> bool la bat buoc ouput la true false
    def perform_action(self,robot_action:RobotAction) -> int:
        
        if(robot_action == RobotAction.LEFT):
            if(self.robot_pos[1] > 0):
                self.robot_pos[1] -= 1
        if(robot_action == RobotAction.RIGHT):
            if(self.robot_pos[1] < self.grid_cols - 1):
                self.robot_pos[1] += 1
        if(robot_action == RobotAction.UP):
            if(self.robot_pos[0] > 0):
                self.robot_pos[0] -= 1
        if(robot_action == RobotAction.DOWN):
            if(self.robot_pos[0] < self.grid_rows - 1):
                self.robot_pos[0] += 1
        if(self.robot_pos == self.target_pos): return 1 # OK ne
        elif(tuple(self.robot_pos) in self.obstacles):
            return 0
        else:
            return -1
    
    def render(self):
        # Print current state on console
        for r in range(self.grid_rows):
            for c in range(self.grid_cols):

                if([r,c] == self.robot_pos):
                    print(GridTile.ROBOT, end=' ')
                elif([r,c] == self.target_pos):
                    print(GridTile.TARGET, end=' ')
                elif(tuple([r,c]) in self.obstacles):
                    print(GridTile.OBSTACLE, end=' ')
                else:
                    print(GridTile._FLOOR,end = ' ')
            print() # new line
        print() # new line

        self._process_events()

        # clear to white background, otherwise text with varying length will leave behind prior rendered portions
        self.window_surface.fill((255,255,255))

        # Print current state on console
        for r in range(self.grid_rows):
            for c in range(self.grid_cols):
                
                # Draw floor
                pos = (c * self.cell_width, r * self.cell_height)
                self.window_surface.blit(self.floor_img, pos)

                if([r,c] == self.target_pos):
                    # Draw target
                    self.window_surface.blit(self.goal_img, pos)

                if([r,c] == self.robot_pos):
                    # Draw robot
                    self.window_surface.blit(self.robot_img, pos)
                if(tuple([r,c]) in self.obstacles):
                    self.window_surface.blit(self.obstacle_img,pos)
                
        text_img = self.action_font.render(f'Action: {self.last_action}', True, (0,0,0), (255,255,255))
        text_pos = (0, self.window_size[1] - self.action_info_height)
        self.window_surface.blit(text_img, text_pos)       

        pygame.display.update()
                
        # Limit frames per second
        self.clock.tick(self.fps)  

    def _process_events(self):
        # Process user events, key presses
        for event in pygame.event.get():
            # User clicked on X at the top right corner of window
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if(event.type == pygame.KEYDOWN):
                # User hit escape
                if(event.key == pygame.K_ESCAPE):
                    pygame.quit()
                    sys.exit()
    def _init_pygame(self):
        pygame.init() # initialize pygame
        pygame.display.init() # Initialize the display module

        # Game clock
        self.clock = pygame.time.Clock()

        # Default font
        self.action_font = pygame.font.SysFont("Calibre",30)
        self.action_info_height = self.action_font.get_height()

        # For rendering
        self.cell_height = 64
        self.cell_width = 64
        self.cell_size = (self.cell_width, self.cell_height)        

        # Define game window size (width, height)
        self.window_size = (self.cell_width * self.grid_cols, self.cell_height * self.grid_rows + self.action_info_height)

        # Initialize game window
        self.window_surface = pygame.display.set_mode(self.window_size) 

        # Load & resize sprites
        file_name = path.join(path.dirname(__file__), "sprites/bot_blue.png")
        img = pygame.image.load(file_name)
        self.robot_img = pygame.transform.scale(img, self.cell_size)

        file_name = path.join(path.dirname(__file__), "sprites/floor.png")
        img = pygame.image.load(file_name)
        self.floor_img = pygame.transform.scale(img, self.cell_size)

        file_name = path.join(path.dirname(__file__), "sprites/package.png")
        img = pygame.image.load(file_name)
        self.goal_img = pygame.transform.scale(img, self.cell_size)
        # Add obstacles:
        file_name = path.join(path.dirname(__file__),"sprites/obstacle.png")
        img = pygame.image.load(file_name)
        self.obstacle_img = pygame.transform.scale(img,self.cell_size)


if __name__ == '__main__':
    Warehouse = WarehouseRobot()
    Warehouse.render()
    for i in range(25):
        rand_action = random.choice(list(RobotAction))
        print(rand_action)
        Warehouse.perform_action(rand_action)
        Warehouse.render()

